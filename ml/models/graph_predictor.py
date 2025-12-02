"""
Graph Neural Network for Queue Propagation Prediction
Predicts how queues propagate through corridor using GNN
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, GATConv, global_mean_pool
from torch_geometric.data import Data, Batch
import numpy as np
from typing import List, Dict, Tuple


class GraphQueuePredictor(nn.Module):
    """
    Graph Neural Network for predicting queue propagation across intersections
    
    Architecture:
    - Input: Node features (queue lengths, flows, speeds per intersection)
    - Edge features: Distance, connectivity strength
    - Output: Predicted queue lengths at next time step
    """
    
    def __init__(
        self,
        input_dim: int = 16,  # Features per intersection
        hidden_dim: int = 128,
        output_dim: int = 4,  # Predict 4 approach queues
        num_layers: int = 3,
        dropout: float = 0.1,
        use_attention: bool = True
    ):
        super(GraphQueuePredictor, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.num_layers = num_layers
        
        # Initial projection
        self.input_proj = nn.Linear(input_dim, hidden_dim)
        
        # Graph convolutional layers
        self.conv_layers = nn.ModuleList()
        self.norm_layers = nn.ModuleList()
        
        ConvLayer = GATConv if use_attention else GCNConv
        
        for i in range(num_layers):
            if use_attention:
                # Graph Attention Network
                self.conv_layers.append(
                    GATConv(hidden_dim, hidden_dim, heads=4, concat=False, dropout=dropout)
                )
            else:
                # Graph Convolutional Network
                self.conv_layers.append(
                    GCNConv(hidden_dim, hidden_dim)
                )
            
            self.norm_layers.append(nn.LayerNorm(hidden_dim))
        
        # Prediction heads
        self.queue_predictor = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, output_dim)
        )
        
        self.spillback_risk_predictor = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, 1),
            nn.Sigmoid()
        )
        
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, data: Data) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass
        
        Args:
            data: PyG Data object with:
                - x: Node features [num_nodes, input_dim]
                - edge_index: Graph connectivity [2, num_edges]
                - edge_attr: Edge features [num_edges, edge_dim] (optional)
                - batch: Batch assignment [num_nodes] (for batched graphs)
        
        Returns:
            queue_predictions: [num_nodes, output_dim]
            spillback_risk: [num_nodes, 1]
        """
        x, edge_index = data.x, data.edge_index
        edge_attr = data.edge_attr if hasattr(data, 'edge_attr') else None
        
        # Initial projection
        x = self.input_proj(x)
        x = F.relu(x)
        
        # Graph convolutions with residual connections
        for i, (conv, norm) in enumerate(zip(self.conv_layers, self.norm_layers)):
            identity = x
            
            if edge_attr is not None and hasattr(conv, 'edge_attr'):
                x = conv(x, edge_index, edge_attr=edge_attr)
            else:
                x = conv(x, edge_index)
            
            x = norm(x)
            x = F.relu(x)
            x = self.dropout(x)
            
            # Residual connection
            x = x + identity
        
        # Predictions
        queue_pred = self.queue_predictor(x)
        queue_pred = F.relu(queue_pred)  # Queues are non-negative
        
        spillback_risk = self.spillback_risk_predictor(x)
        
        return queue_pred, spillback_risk
    
    def predict_corridor(self, intersection_states: List[Dict]) -> Dict:
        """
        Predict queue propagation for a corridor
        
        Args:
            intersection_states: List of intersection state dicts
        
        Returns:
            predictions: Dict with predicted queues and spillback risks
        """
        self.eval()
        
        with torch.no_grad():
            # Convert to graph
            data = self._states_to_graph(intersection_states)
            
            # Predict
            queue_pred, spillback_risk = self.forward(data)
            
            # Convert to numpy
            queue_pred_np = queue_pred.cpu().numpy()
            spillback_risk_np = spillback_risk.cpu().numpy()
            
            # Package results
            predictions = {
                'predicted_queues': queue_pred_np.tolist(),
                'spillback_risks': spillback_risk_np.flatten().tolist(),
                'max_queue': float(queue_pred_np.max()),
                'total_queue': float(queue_pred_np.sum()),
                'high_risk_intersections': [
                    i for i, risk in enumerate(spillback_risk_np.flatten())
                    if risk > 0.7
                ]
            }
            
            return predictions
    
    def _states_to_graph(self, intersection_states: List[Dict]) -> Data:
        """Convert intersection states to PyG graph"""
        num_nodes = len(intersection_states)
        
        # Extract node features
        node_features = []
        for state in intersection_states:
            features = [
                state['queues'][0], state['queues'][1], state['queues'][2], state['queues'][3],
                state['flows'][0], state['flows'][1], state['flows'][2], state['flows'][3],
                state['speeds'][0], state['speeds'][1], state['speeds'][2], state['speeds'][3],
                state['current_phase'],
                state['phase_elapsed'],
                state['hour'] / 24.0,  # Normalize
                state.get('visibility', 100.0) / 100.0  # Normalize
            ]
            node_features.append(features)
        
        x = torch.tensor(node_features, dtype=torch.float32)
        
        # Create linear corridor topology (each intersection connects to neighbors)
        edge_list = []
        for i in range(num_nodes - 1):
            # Bidirectional edges
            edge_list.append([i, i + 1])
            edge_list.append([i + 1, i])
        
        if edge_list:
            edge_index = torch.tensor(edge_list, dtype=torch.long).t().contiguous()
        else:
            # Single intersection case
            edge_index = torch.empty((2, 0), dtype=torch.long)
        
        data = Data(x=x, edge_index=edge_index)
        
        return data


class QueuePropagationLoss(nn.Module):
    """Custom loss for queue prediction with physics constraints"""
    
    def __init__(self, conservation_weight: float = 0.1):
        super(QueuePropagationLoss, self).__init__()
        self.conservation_weight = conservation_weight
    
    def forward(
        self, 
        pred_queues: torch.Tensor, 
        true_queues: torch.Tensor,
        current_queues: torch.Tensor,
        flow_rates: torch.Tensor
    ) -> torch.Tensor:
        """
        Compute loss with physics-based constraints
        
        Args:
            pred_queues: Predicted queue lengths [batch, num_intersections, 4]
            true_queues: Ground truth queue lengths [batch, num_intersections, 4]
            current_queues: Current queue lengths [batch, num_intersections, 4]
            flow_rates: Flow rates [batch, num_intersections, 4]
        """
        # MSE on predictions
        mse_loss = F.mse_loss(pred_queues, true_queues)
        
        # Conservation of vehicles: queue change should match flow balance
        queue_change = pred_queues - current_queues
        # This is simplified; in practice you'd model inflow - outflow
        conservation_penalty = torch.mean(torch.abs(queue_change))
        
        total_loss = mse_loss + self.conservation_weight * conservation_penalty
        
        return total_loss


def create_training_batch(corridor_samples: List[Dict]) -> Batch:
    """
    Create a batch of corridor graphs for training
    
    Args:
        corridor_samples: List of dicts with 'states', 'targets', etc.
    
    Returns:
        Batch of PyG Data objects
    """
    graphs = []
    
    for sample in corridor_samples:
        # Convert sample to graph
        num_intersections = len(sample['states'])
        
        # Node features
        node_features = []
        for state in sample['states']:
            features = [
                state['north_queue'], state['south_queue'], 
                state['east_queue'], state['west_queue'],
                state['north_flow'], state['south_flow'],
                state['east_flow'], state['west_flow'],
                state['north_speed'], state['south_speed'],
                state['east_speed'], state['west_speed'],
                state['current_phase'],
                state['phase_elapsed'],
                state['hour'] / 24.0,
                state.get('visibility', 100.0) / 100.0
            ]
            node_features.append(features)
        
        x = torch.tensor(node_features, dtype=torch.float32)
        
        # Edge index
        edge_list = []
        for i in range(num_intersections - 1):
            edge_list.extend([[i, i + 1], [i + 1, i]])
        
        if edge_list:
            edge_index = torch.tensor(edge_list, dtype=torch.long).t()
        else:
            edge_index = torch.empty((2, 0), dtype=torch.long)
        
        # Target labels
        target_queues = []
        for target in sample['targets']:
            target_queues.append([
                target['north_queue'], target['south_queue'],
                target['east_queue'], target['west_queue']
            ])
        
        y = torch.tensor(target_queues, dtype=torch.float32)
        
        data = Data(x=x, edge_index=edge_index, y=y)
        graphs.append(data)
    
    # Create batch
    batch = Batch.from_data_list(graphs)
    
    return batch


if __name__ == "__main__":
    # Example usage
    model = GraphQueuePredictor(
        input_dim=16,
        hidden_dim=128,
        output_dim=4,
        num_layers=3
    )
    
    print(f"Model created with {sum(p.numel() for p in model.parameters())} parameters")
    
    # Test forward pass
    dummy_data = Data(
        x=torch.randn(4, 16),  # 4 intersections
        edge_index=torch.tensor([[0, 1, 1, 2, 2, 3], [1, 0, 2, 1, 3, 2]], dtype=torch.long)
    )
    
    queue_pred, risk_pred = model(dummy_data)
    print(f"Queue predictions shape: {queue_pred.shape}")
    print(f"Risk predictions shape: {risk_pred.shape}")

