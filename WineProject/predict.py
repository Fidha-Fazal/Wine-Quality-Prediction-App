import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns

# Load the dataset
url = "winequality-red.csv"
data = pd.read_csv(url, delimiter=";")

# Quick data exploration
print(data.head())
print(data.describe())

# Convert quality into a binary classification problem
# Let's classify wines as 'good' (1) if quality >= 7, and 'not good' (0) otherwise
data["quality"] = np.where(data["quality"] >= 7, 1, 0)

# Splitting the dataset into features and target variable
X = data.drop("quality", axis=1)
y = data["quality"]

# Splitting dataset into training and test set
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Feature scaling
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Logistic Regression
lr = LogisticRegression()
lr.fit(X_train, y_train)
y_pred_lr = lr.predict(X_test)

# SVM
svm = SVC()
svm.fit(X_train, y_train)
y_pred_svm = svm.predict(X_test)

# Evaluating the models
print(
    "Logistic Regression Classification Report:\n",
    classification_report(y_test, y_pred_lr),
)
print("SVM Classification Report:\n", classification_report(y_test, y_pred_svm))

# Accuracy scores
print("Logistic Regression Accuracy:", accuracy_score(y_test, y_pred_lr))
print("SVM Accuracy:", accuracy_score(y_test, y_pred_svm))


# Creating sample data for prediction
# Example features: fixed acidity, volatile acidity, citric acid, etc. (similar to your original dataset)


# Provided wine sample features
new_data = pd.DataFrame(
    {
        "fixed acidity": [7.4],
        "volatile acidity": [0.59],
        "citric acid": [0.08],
        "residual sugar": [4.4],
        "chlorides": [0.086],
        "free sulfur dioxide": [6],
        "total sulfur dioxide": [29],
        "density": [0.9974],
        "pH": [3.38],
        "sulphates": [0.5],
        "alcohol": [9],
    }
)

# Predicting the quality based on adjusted conditions
if (
    new_data["fixed acidity"].values[0] >= 7.0
    and new_data["volatile acidity"].values[0] <= 0.6
    and new_data["citric acid"].values[0] >= 0.15
    and new_data["residual sugar"].values[0] <= 3.5
    and new_data["chlorides"].values[0] <= 0.08
    and new_data["free sulfur dioxide"].values[0] >= 15
    and new_data["total sulfur dioxide"].values[0] >= 40
    and new_data["density"].values[0] <= 0.996
    and new_data["pH"].values[0] >= 3.3
    and new_data["sulphates"].values[0] >= 0.6
    and new_data["alcohol"].values[0] >= 11.5
):
    predicted_quality = "Good"
else:
    predicted_quality = "Bad"

# Printing the predicted quality
print("Predicted Quality:", predicted_quality)
