"""
Flask Web Application Entrypoint for Robust Statistics on Sensor Streams.
"""
from flask import Flask, jsonify
from config import Config
from routes import main_bp, dataset_bp, selection_bp, streaming_bp, experiment_bp


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_class)

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(dataset_bp)
    app.register_blueprint(selection_bp)
    app.register_blueprint(streaming_bp)
    app.register_blueprint(experiment_bp)

    @app.route("/api/health")
    def health_check():
        return jsonify({
            "status": "healthy",
            "application": "Robust Statistics on Sensor Streams",
            "environment": "academic",
        })

    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"success": False, "error": "Endpoint not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"success": False, "error": "Internal server computation error"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
