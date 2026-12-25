
import mlflow.pyfunc


class TicketRouterModel(mlflow.pyfunc.PythonModel):

    def load_context(self, context):

        from src.predictor import Predictor

        self.predictor = Predictor(
            context.artifacts["model_dir"]
        )

    def predict(self, context, model_input, params=None):

        if hasattr(model_input, "columns"):
            texts = model_input["text"].tolist()
        else:
            texts = list(model_input)

        return [
            self.predictor.predict(t)["queue"]
            for t in texts
        ]
