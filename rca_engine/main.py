import pandas as pd
import sys
import os

# Ensure we can import modules from local directory
sys.path.append(os.getcwd())

from rca_engine.src.pipeline import RCAEngine
from rca_engine.src.memory import MemoryEngine
from rca_engine.src.preprocessing import Preprocessor

def main():
    input_path = 'rca_engine/data/input.csv'
    output_path = 'rca_engine/data/output.csv'

    print(f"Loading data from {input_path}...")
    try:
        df = pd.read_csv(input_path)
    except FileNotFoundError:
        print(f"Error: File {input_path} not found.")
        return

    # 1. Prepare Memory
    print("Initializing Memory Engine...")
    memory = MemoryEngine()

    # Preprocess the entire dataframe first to get 'cleaned_text' for training
    # We need cleaned text for the memory engine training
    preprocessor = Preprocessor()
    df['cleaned_text'] = df['Concatenated Info'].apply(preprocessor.clean_text)

    # Train on rows that already have an RCA (Historical Data)
    # In a real scenario, this might come from a separate database or file
    train_df = df[df['RCA'].notna() & (df['RCA'] != '')].copy()
    print(f"Training memory on {len(train_df)} historical cases...")
    memory.train(train_df)

    # 2. Initialize Engine
    engine = RCAEngine(memory_engine=memory)

    # 3. Process Rows
    print("Processing incidents...")
    results = []

    for idx, row in df.iterrows():
        # strict=False allows processing even if some columns missing
        incident_data = row.to_dict()

        # Only process if RCA is empty (simulate new cases), OR process all to show suggestions?
        # Let's process everything to demonstrate the engine's output in 'Suggested' columns

        output = engine.process_incident(incident_data)

        results.append({
            'Suggested RCA': output['RCA'],
            'Suggested Action Plan': output['Action Plan'],
            'Suggested ETR': output['ETR'],
            'Suggested Owner': output['Owner'],
            'Suggested Status': output['Status'],
            'Confidence': output['Confidence'],
            'Source': output['Source'],
            'Priority': output['Priority'],
            'Tags': ", ".join(output['Tags'])
        })

    # 4. Save Results
    results_df = pd.DataFrame(results)
    final_df = pd.concat([df, results_df], axis=1)

    print(f"Saving results to {output_path}...")
    final_df.to_csv(output_path, index=False)
    print("Done.")

if __name__ == "__main__":
    main()
