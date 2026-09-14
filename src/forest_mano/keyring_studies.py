import os

os.environ['BEIWE_URL'] = 'https://studies.beiwe.org' #Insert server name here (e.g. https://studies.beiwe.org)
os.environ['BEIWE_USERNAME'] = 'stellenli' # Insert username to Beiwe deployment (what you enter when you log in to https://studies.beiwe.org or whatever Beiwe deployment you're using)
os.environ['BEIWE_PASSWORD'] = 'Liziyue1211.' # Insert password to Beiwe Deployment (what you enter as the password when you log in to your Beiwe deployment
os.environ['BEIWE_ACCESS_KEY'] = 'QIir4xPSDPPdTn2tX8+GgVpL4ZdvHPJHkUeFrc1aR1SRx+2kZlAiYiJR+RT2yFPX' #Insert data-download API access key. To get this, click "manage credentials" at the top of the Beiwe deployment, under "Generate New Data-Download API Access Credentials"
os.environ['BEIWE_SECRET_KEY'] = 'h2eimreD/R0rYT8L5VFR9AHpIGzyUc021sqMAV1KdY0Wls/KENRZQ6zHvMQcEcLP' #Insert data-download API secret key
os.environ['TABLEAU_ACCESS_KEY'] = 'QIir4xPSDPPdTn2tX8+GgVpL4ZdvHPJHkUeFrc1aR1SRx+2kZlAiYiJR+RT2yFPX' #Insert tableau API access key. To get this, click "manage credentials" at the top of the Beiwe deployment, then scroll down under "Manage Tableau Credentials" and click "Generate A New API Key"
os.environ['TABLEAU_SECRET_KEY'] = 'h2eimreD/R0rYT8L5VFR9AHpIGzyUc021sqMAV1KdY0Wls/KENRZQ6zHvMQcEcLP' #Insert tableau API secret key

