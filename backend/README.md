
To install bindings module:
```powershell
.\.venv\Scripts\python.exe -m pip install -e .\backend
```
from project root


possible address normalizer: https://github.com/GreenBuildingRegistry/usaddress-scourgify?tab=readme-ov-file


To start self-hosted OSRM:

from `Code/osrm-data/` directory:   
```powershell
docker run -t -i -p 5000:5000 -v "${PWD}:/data" ghcr.io/project-osrm/osrm-backend osrm-routed --algorithm mld /data/michigan.osrm
```

Make requests using:
```powershell
curl "http://localhost:5000/{service}/v1/driving/{coordinates;format:{lng,lat;lng,lat;...}}"
```

For example, getting route between two coordinates
```powershell
curl "http://localhost:5000/route/v1/driving/-83.064416,42.359425;-82.981658,42.36212"
```
