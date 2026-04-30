from app.evaluator import Evaluator
import json

def run():
    print("Running evaluation on test dataset...")
    evaluator = Evaluator(
        test_data_path="data/test_dataset.json",
        output_path="evaluation/results.json"
    )
    
    report = evaluator.evaluate()
    
    print("\nEvaluation Completed!")
    print(f"Total Cases: {report['metrics']['total_test_cases']}")
    print(f"Intent Accuracy: {report['metrics']['intent_accuracy_percentage']}%")
    print(f"Entity Accuracy: {report['metrics']['entity_accuracy_percentage']}%")
    print(f"Average Response Quality: {report['metrics']['average_response_quality_score']} / 5.0")
    print(f"\nDetailed results saved to evaluation/results.json")

if __name__ == "__main__":
    run()
