# Mohitha Beauty Parlour

A Flask booking website for Mohitha Beauty Parlour.

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="change-me"
export DATA_DIR="./instance"
flask --app app run --debug
```

Open `http://127.0.0.1:5000`.

Set `PRODUCTION=1` and a strong `SECRET_KEY` when deploying.