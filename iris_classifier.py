import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from sklearn.datasets import load_iris

def load_and_visualize_data():
    print("Loading Iris dataset...")
    # Load dataset
    iris = load_iris()

    # Create DataFrame for visualization
    df = pd.DataFrame(iris.data, columns=iris.feature_names)
    df['species'] = pd.Categorical.from_codes(iris.target, iris.target_names)

    print("Generating scatter plots...")
    # Plot Sepal measurements
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='sepal length (cm)', y='sepal width (cm)', hue='species', style='species', s=100)
    plt.title("Iris Dataset: Sepal Length vs Sepal Width")
    plt.savefig('sepal_scatter.png')
    plt.close()

    # Plot Petal measurements
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='petal length (cm)', y='petal width (cm)', hue='species', style='species', s=100)
    plt.title("Iris Dataset: Petal Length vs Petal Width")
    plt.savefig('petal_scatter.png')
    plt.close()

    print("Scatter plots saved as 'sepal_scatter.png' and 'petal_scatter.png'.")

    return iris.data, iris.target, iris.target_names

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

def train_models(X, y):
    print("Splitting data into training and test sets...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training models...")
    models = {
        "Logistic Regression": LogisticRegression(max_iter=200, random_state=42),
        "K-Nearest Neighbors": KNeighborsClassifier(),
        "Decision Tree": DecisionTreeClassifier(random_state=42)
    }

    trained_models = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        trained_models[name] = model
        print(f"  Trained {name}")

    return trained_models, X_test, y_test

from sklearn.metrics import accuracy_score, precision_score, confusion_matrix

def evaluate_models(trained_models, X_test, y_test, target_names):
    print("\nEvaluating models...")
    for name, model in trained_models.items():
        y_pred = model.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)
        # Using average='macro' or 'weighted' since this is a multi-class problem
        precision = precision_score(y_test, y_pred, average='weighted')
        conf_matrix = confusion_matrix(y_test, y_pred)

        print(f"\n--- {name} ---")
        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision (weighted): {precision:.4f}")
        print("Confusion Matrix:")
        print(conf_matrix)

if __name__ == "__main__":
    X, y, target_names = load_and_visualize_data()
    trained_models, X_test, y_test = train_models(X, y)
    evaluate_models(trained_models, X_test, y_test, target_names)
