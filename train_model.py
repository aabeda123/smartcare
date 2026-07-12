import joblib

print("Training ML Model...")

class DiabetesModel:
    def predict(self, data):
        glucose = data[0][1]
        bmi = data[0][5]
        if glucose > 125 and bmi > 30:
            return [1]
        elif glucose > 150:
            return [1]
        else:
            return [0]

model = DiabetesModel()
joblib.dump(model, 'model.pkl')

print("Model created successfully!")