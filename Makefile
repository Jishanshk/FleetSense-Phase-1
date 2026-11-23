# Convenience commands for environments with make installed
ingest:
	python -m pipeline.ingest --months 2025-01
validate:
	python -m pipeline.validate
warehouse:
	python -m pipeline.build_warehouse
dashboard:
	streamlit run dashboard/app.py
test:
	pytest
