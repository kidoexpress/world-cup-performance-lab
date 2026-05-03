from src.model import train_model


if __name__ == "__main__":
    metrics = train_model()
    print(f"Rows: {metrics['rows']}")
    print(f"Accuracy: {metrics['accuracy']:.2%}")
    print(metrics["report"])
    print(f"Saved model to {metrics['model_path']}")
