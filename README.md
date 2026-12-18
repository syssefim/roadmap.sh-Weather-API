# <img src="roadmap.png" width="35" align="top" /> Weather API

Weather API project from [roadmap.sh](https://roadmap.sh/projects/weather-api-wrapper-service) Backend Developer Roadmap. 

## 📝 About the Project

A weather API that fetches and returns weather data from a 3rd party API (Visual Crossing).


## 📌 Requirements

- Python 3 with the packages in `requirements.txt` (`pip install -r requirements.txt`)
- A running Redis instance (defaults to `redis://localhost:6379/0`)
- A free [Visual Crossing](https://www.visualcrossing.com/) API key

Copy the example environment file and fill in your API key:
```
cp .env.example .env
```
To use a different Redis instance, change `REDIS_CONNECTION_STRING` in `.env`.

## ▶️ Running the Project

Start the server:
```
python3 app.py
```

Then, in another terminal, request the weather for a location:
```
curl "http://127.0.0.1:6767/New%20York,USA"
```


---

<div align="center">
  <p>
    Serafim Sharkov • 2026
  </p>
  <p>
    <a href="https://github.com/syssefim">GitHub</a> • 
    <a href="https://www.linkedin.com/in/serafim-sharkov/">LinkedIn</a>
  </p>
</div>
