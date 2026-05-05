# IndiaHouse AI - Real House Price Predictor

A Flask + Machine Learning web app that predicts house prices using the uploaded real property dataset: `House Price India.xlsx`.

## Run locally

```bash
pip3 install -r requirements.txt
python3 train_model.py
python3 app.py
```

Open:

```text
http://127.0.0.1:5001
```

## Files

- `train_model.py` trains the ML model from Excel data.
- `app.py` runs the Flask API and website.
- `templates/index.html` is the website UI.
- `static/style.css` and `static/script.js` handle design and prediction requests.
- `data/House Price India.xlsx` is the real dataset.
