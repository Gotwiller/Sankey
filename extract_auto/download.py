from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import time
#from sso_passport import SSOPassport

# Configuration du dossier de téléchargement
download_dir = r"C:\Users\GMX3\Documents\Gautier\1_MaMission\1_Collect_the_data\ExtractAuto\Downloads"
if not os.path.exists(download_dir):
    os.makedirs(download_dir)

# Configuration de Chrome
options = webdriver.ChromeOptions()
options.add_experimental_option("prefs", {
    "download.default_directory": download_dir,
    "download.prompt_for_download": False,
})

# Lancement du navigateur
driver = webdriver.Chrome(options=options)

try:    
    ### Connexion
    driver.get("https://dsext001-eu1-215dsi0708.iam.3dexperience.3ds.com/cas/login?service=https%3A%2F%2Fanalytics.3dexperience.3ds.com%2Fkbn%2Fapp%2Fopensearch_dashboards_overview#/")

    cookie_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "refuse"))
    )
    cookie_button.click()

    input_username = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located((By.ID, "username"))
    )
    input_username.send_keys("gmx3")

    submit_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "input.uwa-submit-submit"))
    )
    submit_button.click()

    input_password = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located((By.ID, "password"))
    )
    input_password.send_keys("test1234")

    connection_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "input.uwa-submit-submit"))
    )
    connection_button.click()  

    ### Selection du tenant 
    input_element = WebDriverWait(driver, 60).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "input[data-test-subj='comboBoxSearchInput']"))
    )

    input_element.send_keys("3dexcite_analytics")

    confirm_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-test-subj='confirm']"))
    )
    confirm_button.click()

    time.sleep(5)

    ### Ouverture de la visu via le lien 
    driver.get(f"https://analytics.3dexperience.3ds.com/kbn/app/visualize#/edit/81f58410-4c24-11f0-88f9-ad03bcdf7af4?_g=(filters:!(),refreshInterval:(pause:!t,value:0),time:(from:now-7d,to:now))&_a=(filters:!(('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.app.name,negate:!f,params:(query:xHighlight),type:phrase),query:(match_phrase:(wa.event.app.name:xHighlight))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:source.is_internal_ip,negate:!f,params:(query:!f),type:phrase),query:(match_phrase:(source.is_internal_ip:!f))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.label,negate:!t,params:(query:graphicCard),type:phrase),query:(match_phrase:(wa.event.label:graphicCard))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.label,negate:!t,params:(query:'3d_loading_completion'),type:phrase),query:(match_phrase:(wa.event.label:'3d_loading_completion')))),linked:!f,query:(language:kuery,query:''),uiState:(vis:(columnsWidth:!((colIndex:3,width:283.5),(colIndex:1,width:234.625),(colIndex:0,width:234.46875),(colIndex:2,width:298),(colIndex:4,width:128.40625),(colIndex:5,width:168)),sortColumn:(colIndex:0,direction:desc))),vis:(aggs:!((enabled:!t,id:'1',params:(),schema:metric,type:count),(enabled:!t,id:'5',params:(customLabel:timestamp,field:event._start_seconds,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:12000),schema:bucket,type:terms),(enabled:!t,id:'2',params:(customLabel:label,field:wa.event.label,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'6',params:(field:user.hash,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'8',params:(customLabel:pd1,field:wa.event.personal_dimension.pd1,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:300),schema:bucket,type:terms),(enabled:!t,id:'12',params:(customLabel:Action,field:wa.event.action,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms),(enabled:!t,id:'9',params:(customLabel:pd20,field:wa.event.personal_dimension.pd20,missingBucket:!t,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms)),params:(perPage:10,percentageCol:'',row:!f,showMetricsAtAllLevels:!f,showPartialRows:!f,showTotal:!f,totalFunc:sum),title:Table_externes_xH,type:table))")

    time.sleep(10)
    
    ### Extraction des données
    timerange = 30  # days
    delta_range = 24  # hours
    total_hours = timerange * 24
    time_value = []
    
    for start_hour in range(total_hours, 0, -delta_range):
        end_hour = start_hour - delta_range
        # Si end_hour est négatif, on le ramène à 0 (pour éviter "now-0h")
        end_hour = max(end_hour, 0)

        # Construire la plage horaire
        start = f"now-{start_hour}h"
        end = f"now-{end_hour}h" if end_hour > 0 else "now"

        time_value.append(f"from:{start},to:{end}")

    # Afficher le résultat
    for item in time_value:
        print(item)

    for tv in time_value:
        driver.get(f"https://analytics.3dexperience.3ds.com/kbn/app/visualize#/edit/81f58410-4c24-11f0-88f9-ad03bcdf7af4?_g=(filters:!(),refreshInterval:(pause:!t,value:0),time:({tv}))&_a=(filters:!(('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.app.name,negate:!f,params:(query:xHighlight),type:phrase),query:(match_phrase:(wa.event.app.name:xHighlight))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:source.is_internal_ip,negate:!f,params:(query:!f),type:phrase),query:(match_phrase:(source.is_internal_ip:!f))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.label,negate:!t,params:(query:graphicCard),type:phrase),query:(match_phrase:(wa.event.label:graphicCard))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.label,negate:!t,params:(query:'3d_loading_completion'),type:phrase),query:(match_phrase:(wa.event.label:'3d_loading_completion')))),linked:!f,query:(language:kuery,query:''),uiState:(vis:(columnsWidth:!((colIndex:3,width:283.5),(colIndex:1,width:234.625),(colIndex:0,width:234.46875),(colIndex:2,width:298),(colIndex:4,width:128.40625),(colIndex:5,width:168)),sortColumn:(colIndex:0,direction:desc))),vis:(aggs:!((enabled:!t,id:'1',params:(),schema:metric,type:count),(enabled:!t,id:'5',params:(customLabel:timestamp,field:event._start_seconds,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:12000),schema:bucket,type:terms),(enabled:!t,id:'2',params:(customLabel:label,field:wa.event.label,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'6',params:(field:user.hash,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'8',params:(customLabel:pd1,field:wa.event.personal_dimension.pd1,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:300),schema:bucket,type:terms),(enabled:!t,id:'12',params:(customLabel:Action,field:wa.event.action,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms),(enabled:!t,id:'9',params:(customLabel:pd20,field:wa.event.personal_dimension.pd20,missingBucket:!t,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms)),params:(perPage:10,percentageCol:'',row:!f,showMetricsAtAllLevels:!f,showPartialRows:!f,showTotal:!f,totalFunc:sum),title:Table_externes_xH,type:table))")
        time.sleep(10)

        download_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "div.euiDataGrid__controls button.euiButtonEmpty.euiButtonEmpty--primary.euiButtonEmpty--xSmall"))
        )
        download_button.click()

        time.sleep(2)  

        raw_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "div.euiContextMenuPanel button.euiContextMenuItem--small:first-child"))
        )
        raw_button.click()
        download_button.click() # Fermer le menu après le clic

        # 4. Attendre la fin du téléchargement
        time.sleep(10)  

        ### Verifier que le fichier est bien téléchargé
        file = os.path.join("Downloads", "Table_externes_xH-raw.csv")

        if os.path.exists(file):
            print(f"Le fichier existe.")
        else:
            print(f"Le fichier n'existe pas.")
            # REDUIRE deltarange

        date_str = time.strftime("%Y%m%d")

        ### Le renommer avec la date
        date_d = "debut"
        date_f = "fin"

        os.rename(
            os.path.join("Downloads", "Table_externes_xH-raw.csv"),
            os.path.join("Downloads", f"Data_{tv}.csv")
        )

finally:
    driver.quit()

### Nettoyer les données avec une fonction

### Archiver ancien dataset

### Merge ancien et dataset du jour