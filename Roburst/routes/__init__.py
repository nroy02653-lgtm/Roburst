from .main_routes import main_bp
from .dataset_routes import dataset_bp
from .selection_routes import selection_bp
from .streaming_routes import streaming_bp
from .experiment_routes import experiment_bp

__all__ = ["main_bp", "dataset_bp", "selection_bp", "streaming_bp", "experiment_bp"]
