# ArtemisII Stalker
 
A live tracking dashboard for the Artemis II mission — the first crewed lunar flyby in over 50 years. Built in 48 hours during a hackathon, the night after launch.

**Live URL**: https://artemis2istalker.vercel.app/
 
 
## What it does
 
**Trajectory page**: shows real live data abour Orion (distance from earth in km, distance to the moon in km, velocity in km/s, and mission phase), and a simle visualisation of Orions' path
 
**Spacecraft page**: There's an interactive simple model of Orion that when you click on a given part it light up and provides data about who made it where is it from, what is exacly it's pourpose and some more engineering facts
 
 
## Tech stack
 
**Backend — Python**
- `Flask` — web server and API
- `nasa.py` — queries NASA JPL Horizons, the same ephemeris system used by NASA engineers, for real-time spacecraft position and velocity vectors
- `atmosphere.py` — implements the International Standard Atmosphere (ISA) model, computing temperature, pressure, air density and speed of sound at any altitude
 
**Frontend — HTML / CSS / JavaScript**
- Vanilla JS with Canvas API for the simple orion path
- Inline SVG rocket diagram with click interactions
- No frameworks, no libraries — everything hand-written
 
**Deployment**
- deployed through vercel with serverless functions for the python API
 
 
## APIs
 
**NASA JPL Horizons**: real-time data for the Orion spacecraft and Moon. Free, no key required. 
 
 
## Run locally
 
```bash
git clone https://github.com/yourusername/ArtemisIIstalker
cd ArtemisIIstalker
pip install flask flask-cors requests python-dotenv
python backend/server.py
```
 
Then open `http://localhost:5000`
 

## Project structure
 
```
ArtemisIIstalker/
    api/
        index.py
    backend/
        atmosphere.py
        nasa.py
        server.py
    frontend/
        app.ja
        index.html
        spacecraft.html
        style.css
    vercel.json
```
 
 
