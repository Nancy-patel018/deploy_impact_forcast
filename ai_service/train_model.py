import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, accuracy_score
import pickle
import os

def train_deployment_models(csv_path):
    print(f"Loading data from {csv_path}...")
    df = pd.read_csv(csv_path)

    # Features for performance prediction
    # We use current metrics to predict 'after' metrics
    features = ['cpu_utilization', 'memory_usage', 'network_latency', 'code_diff_size', 'files_changed']
    
    X = df[features]
    
    # 1. Predict CPU After
    y_cpu = df['cpu_after']
    X_train, X_test, y_train, y_test = train_test_split(X, y_cpu, test_size=0.2, random_state=42)
    cpu_model = RandomForestRegressor(n_estimators=100, random_state=42)
    cpu_model.fit(X_train, y_train)
    print(f"CPU Prediction Model RMSE: {np.sqrt(mean_squared_error(y_test, cpu_model.predict(X_test)))}")

    # 2. Predict Latency After
    y_latency = df['latency_after']
    X_train, X_test, y_train, y_test = train_test_split(X, y_latency, test_size=0.2, random_state=42)
    latency_model = RandomForestRegressor(n_estimators=100, random_state=42)
    latency_model.fit(X_train, y_train)
    print(f"Latency Prediction Model RMSE: {np.sqrt(mean_squared_error(y_test, latency_model.predict(X_test)))}")

    # 3. Predict Memory After
    y_mem = df['mem_after']
    X_train, X_test, y_train, y_test = train_test_split(X, y_mem, test_size=0.2, random_state=42)
    mem_model = RandomForestRegressor(n_estimators=100, random_state=42)
    mem_model.fit(X_train, y_train)
    print(f"Memory Prediction Model RMSE: {np.sqrt(mean_squared_error(y_test, mem_model.predict(X_test)))}")

    # 4. Predict Deployment Risk (Failure/Rollback)
    # We use 'rollback_triggered' as a categorical target (0 or 1)
    y_risk = df['rollback_triggered'].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(X, y_risk, test_size=0.2, random_state=42)
    risk_model = RandomForestClassifier(n_estimators=100, random_state=42)
    risk_model.fit(X_train, y_train)
    print(f"Risk Prediction Model Accuracy: {accuracy_score(y_test, risk_model.predict(X_test))}")

    # Save models
    os.makedirs('ai_service/models', exist_ok=True)
    with open('ai_service/models/cpu_model.pkl', 'wb') as f:
        pickle.dump(cpu_model, f)
    with open('ai_service/models/latency_model.pkl', 'wb') as f:
        pickle.dump(latency_model, f)
    with open('ai_service/models/mem_model.pkl', 'wb') as f:
        pickle.dump(mem_model, f)
    with open('ai_service/models/risk_model.pkl', 'wb') as f:
        pickle.dump(risk_model, f)
    
    print("Models trained and saved to ai_service/models/")

if __name__ == "__main__":
    csv_file = "deployment_impact_large_dataset.csv"
    if os.path.exists(csv_file):
        train_deployment_models(csv_file)
    else:
        print(f"Error: {csv_file} not found.")
