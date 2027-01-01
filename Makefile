.PHONY: install test backend frontend

install:
	python -m pip install -r backend/requirements.txt
	cd frontend && npm install

test:
	cd backend && python -m pytest -q

backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev
