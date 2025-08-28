from typing import Any

import ray


def init_ray_if_needed():
    if not ray.is_initialized():
        ray.init(ignore_reinit_error=True, include_dashboard=False, log_to_driver=False)


@ray.remote
def run_pipeline_remote(pipeline_cls: Any, stored_path: str, language: str):
    pipeline = pipeline_cls()
    result = pipeline.process_file(stored_path, language=language)
    # Ray returns JSON-serializable objects best; convert dataclasses
    return {
        "text": result.text,
        "entities": result.entities,
        "metadata": result.metadata,
        "issues": [
            {"code": i.code, "message": i.message, "severity": i.severity, "context": i.context}
            for i in result.issues
        ],
        "classification": result.classification,
        "tables": result.tables,
        "relations": result.relations,
    }


