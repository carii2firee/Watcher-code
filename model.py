
import torch 
from torch import nn # nn contains all of pytorches building blocks for neural networks.
import matplotlib.pyplot as plt


weight = 0.7
bias = 0.3

start = 0
end = 1
gap = 0.02
X = torch.arange(start, end, gap).unsqueeze(dim=1) # Equal to the weight of the model.
Y = weight * X + bias # The target value we want out model to hit.


train_split = int(0.8 * len(X))
x_train, y_train = X[:train_split], Y[:train_split]
x_test, y_test = X[train_split:], Y[train_split:]

# A function that plots training data, test data, and predictions.
def plot_predictions(
    train_data=x_train,
    train_labels=y_train,
    test_data=x_test,
    test_labels=y_test,
    predictions=None,
):

    # Plot the training data, test data, and predictions
    plt.figure(figsize=(10, 7))
    plt.scatter(train_data, train_labels, c="blue", s=4,
                label="Training data")

    
    plt.scatter(test_data, test_labels, c="green", s=4,
                label="Test data")

    # IF the predictions are there then scatter plot the texting data on the graph.
    
    if predictions is not None:
        plt.scatter(test_data, predictions, c="red", s=4,
            label="Predictions")
    else:
        print("No predictions to plot.")
        
        
    # Show the legend.
    plt.legend(prop={"size": 14})
    plt.show()

plot_predictions()


# First Pytorch Model. - Create a linear regression model class.
# Almost everythin in pytorch inhererits from nn.module.

# Use the current linear regression model class built to input random float tensors until it alligns with
# the test data built through the linear regressions equation. The common ways a model can do this is through
# gradient descent and back propagation.

class LinearRegressionModel(nn.Module):
    def __init__(self):
        # Constructor
        super().__init__()
        # Define the parameters of the model (these will be adjusted during training using torch's randn)
        self.weights = nn.Parameter(torch.randn(1, dtype=torch.float), requires_grad=True)

        self.bias = nn.Parameter(torch.randn(1, dtype=torch.float), requires_grad=True)

    # Define the forward pass of the model
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.weights * x + self.bias

    
torch.manual_seed(42)
first_model = LinearRegressionModel()

with torch.inference_mode():
    y_preds = first_model(x_test)


plot_predictions(predictions=y_preds)


loss_function = nn.L1Loss()
optimizer = torch.optim.SGD(first_model.parameters(), lr=0.01)

# Training loop
epochs = 1

for epoch in range(epochs):

    # Training mode
    first_model.train()

    # Call the linear regression class or more specifically the forward function to apply the linear regression formula to the x_train value.
    y_pred = first_model(x_train)

    # Calculate the loss by taking the prediciton you made by inputting the data into the linear regression class minus the y value training data.
    loss = loss_function(y_pred, y_train)

    # Zero out the gradients so that it doesnt cascade on top of eachother e.g (1,2,3,...) and instead .3,.4,.5.
    optimizer.zero_grad()

    # Perform the backward pass to calculate the gradients of the loss with respect to the model parameters.
    loss.backward()

    # Update the model parameters based on the calculated gradients.
    optimizer.step()
    
    print(f"Epoch {epoch}, Loss: {loss.item()}")

