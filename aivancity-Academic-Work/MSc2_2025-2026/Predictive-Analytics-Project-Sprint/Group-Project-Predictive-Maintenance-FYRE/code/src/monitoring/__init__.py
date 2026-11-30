"""
Monitoring package
"""
 
# ✅ Import safe: works when executed directly OR as package
try:
    from .data_drift import DataDriftMonitor, compare_datasets, generate_drift_report
    from .performance_tracking import ModelPerformanceTracker
except Exception:
    from data_drift import DataDriftMonitor, compare_datasets, generate_drift_report
    from performance_tracking import ModelPerformanceTracker
 
__all__ = [
    "DataDriftMonitor",
    "compare_datasets",
    "generate_drift_report",
    "ModelPerformanceTracker",
]
 
__version__ = "0.1.0"
__project_name__ = "Prédiction de Risque de Défaillance Industrielle"
__author__ = "Classe de Machine Learning"