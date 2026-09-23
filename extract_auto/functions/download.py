from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
import time
from functions.timerange_generator import generate_time_ranges, format_filename_from_range
from dotenv import load_dotenv
from cryptography.fernet import Fernet

load_dotenv()
#key = os.getenv("ENCRYPTION_KEY")
username = os.getenv("DS_USERNAME")
password = os.getenv("DS_PASSWORD")

def download_data(app, date_min, date_max, delta_range_hours=24):
    apps = ["xH", "3DStory"]
    if app not in apps:
        raise ValueError(f"App must be one of {apps}")
    # Configuration du dossier de téléchargement
    project_path = os.getenv("PROJECT_PATH")
    #cipher_suite = Fernet(key)
    download_dir = os.path.join(project_path, "extract_auto", "Downloads", app)

    with open(os.path.join(project_path, "extract_auto", "functions","pw.enc"), 'rb') as f:
        encrypted_pw = f.read()

    tenant_name = "3dexcite_analytics"

    date_debut = date_min + "T00:00:00.000Z"
    date_fin = date_max + "T00:00:00.000Z"
    liste_fichiers = []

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
        input_username.send_keys(username)

        submit_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.uwa-submit-submit"))
        )
        submit_button.click()

        input_password = WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((By.ID, "password"))
        )
        input_password.send_keys(password)

        connection_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.uwa-submit-submit"))
        )
        connection_button.click()  

        ### Selection du tenant 
        input_element = WebDriverWait(driver, 60).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "input[data-test-subj='comboBoxSearchInput']"))
        )
        input_element.send_keys(tenant_name)

        confirm_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-test-subj='confirm']"))
        )
        confirm_button.click()

        time.sleep(5)

        dates = generate_time_ranges(date_debut, date_fin, delta_range_hours)

        for date in dates:
            # Lien de la visualisation avec le filtre de date
            driver.get(f"https://analytics.3dexperience.3ds.com/kbn/app/visualize?ticket=ST-5942579-RFuKsTdPzIcqwELOMdaR-dsext001#/edit/81f58410-4c24-11f0-88f9-ad03bcdf7af4?_g=(filters:!(),refreshInterval:(pause:!t,value:0),time:({date}))&_a=(filters:!(('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.app.name,negate:!f,params:(query:xHighlight),type:phrase),query:(match_phrase:(wa.event.app.name:xHighlight))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:source.is_internal_ip,negate:!f,params:(query:!f),type:phrase),query:(match_phrase:(source.is_internal_ip:!f))),('$state':(store:appState),meta:(alias:'Exclude%20labels',disabled:!f,index:wa_event,key:query,negate:!f,type:custom,value:'%7B%22bool%22:%7B%22must_not%22:%5B%7B%22match_phrase%22:%7B%22wa.event.label%22:%22graphicCard%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%223d_loading_completion%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22VCXCreateScenarioCmd%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22commands%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22no-key%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22getVISnVIOStatus-retry-on-timeout%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22resources%2Fenoauthoring%2Ffetch%2Fv1%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22resources%2Fenoauthoring%2Fexpand%2Fv2%2Fprogressive%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22VIKnSmall%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22deactivated%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22ENO3DViewBoundingBoxes%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22application%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22resources%2Fmodeler%2Fpno%2Fperson%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22Experience%20visu%20stats%20(during%20save)%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22resources%2Fvplmte%2Fgetallctx%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22notVIKnSmall%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22cvservlet%2Ffetch%2Fv2%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22expandv2%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%223d_imm_loading%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22getRootStats%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22Experience%20data%20stats%20(during%20save)%22%7D%7D,%7B%22match_phrase%22:%7B%22wa.event.label%22:%22ENO3DViewPickingFilter%22%7D%7D%5D%7D%7D'),query:(bool:(must_not:!((match_phrase:(wa.event.label:graphicCard)),(match_phrase:(wa.event.label:'3d_loading_completion')),(match_phrase:(wa.event.label:VCXCreateScenarioCmd)),(match_phrase:(wa.event.label:commands)),(match_phrase:(wa.event.label:no-key)),(match_phrase:(wa.event.label:getVISnVIOStatus-retry-on-timeout)),(match_phrase:(wa.event.label:resources%2Fenoauthoring%2Ffetch%2Fv1)),(match_phrase:(wa.event.label:resources%2Fenoauthoring%2Fexpand%2Fv2%2Fprogressive)),(match_phrase:(wa.event.label:VIKnSmall)),(match_phrase:(wa.event.label:deactivated)),(match_phrase:(wa.event.label:ENO3DViewBoundingBoxes)),(match_phrase:(wa.event.label:application)),(match_phrase:(wa.event.label:resources%2Fmodeler%2Fpno%2Fperson)),(match_phrase:(wa.event.label:'Experience%20visu%20stats%20(during%20save)')),(match_phrase:(wa.event.label:resources%2Fvplmte%2Fgetallctx)),(match_phrase:(wa.event.label:notVIKnSmall)),(match_phrase:(wa.event.label:cvservlet%2Ffetch%2Fv2)),(match_phrase:(wa.event.label:expandv2)),(match_phrase:(wa.event.label:'3d_imm_loading')),(match_phrase:(wa.event.label:getRootStats)),(match_phrase:(wa.event.label:'Experience%20data%20stats%20(during%20save)')),(match_phrase:(wa.event.label:ENO3DViewPickingFilter))))))),linked:!f,query:(language:kuery,query:''),uiState:(vis:(columnsWidth:!((colIndex:3,width:283.5),(colIndex:1,width:234.625),(colIndex:0,width:234.46875),(colIndex:2,width:298),(colIndex:4,width:128.40625),(colIndex:5,width:168)),sortColumn:(colIndex:0,direction:desc))),vis:(aggs:!((enabled:!t,id:'1',params:(),schema:metric,type:count),(enabled:!t,id:'5',params:(customLabel:timestamp,field:event._start_seconds,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:12000),schema:bucket,type:terms),(enabled:!t,id:'2',params:(customLabel:label,field:wa.event.label,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'6',params:(field:user.hash,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'8',params:(customLabel:pd1,field:wa.event.personal_dimension.pd1,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:300),schema:bucket,type:terms),(enabled:!t,id:'12',params:(customLabel:Action,field:wa.event.action,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms),(enabled:!t,id:'9',params:(customLabel:pd20,field:wa.event.personal_dimension.pd20,missingBucket:!t,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms)),params:(perPage:10,percentageCol:'',row:!f,showMetricsAtAllLevels:!f,showPartialRows:!f,showTotal:!f,totalFunc:sum),title:Table_externes_xH,type:table))")
            time.sleep(5)

            try:
                download_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "div.euiDataGrid__controls button.euiButtonEmpty.euiButtonEmpty--primary.euiButtonEmpty--xSmall"))
                )

                time.sleep(15)

                download_button.click()

                raw_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "div.euiContextMenuPanel button.euiContextMenuItem--small:first-child"))
                )
                raw_button.click()
                download_button.click() # Fermer le menu après le clic

                # 4. Attendre la fin du téléchargement
                time.sleep(5)  

                ### Verifier que le fichier est bien téléchargé
                #file = os.path.join("extract_auto", "Downloads", "Table_externes_xH-raw.csv")

                #if os.path.exists(file):
                #    print(f"Le fichier existe.")
                #else:
                #    print(f"Le fichier n'existe pas.")
                    # REDUIRE deltarange

                ### Le renommer avec la date
                filename = format_filename_from_range(date)

                dossier = os.path.join(project_path,"extract_auto", "Downloads", app)

                for fichier in os.listdir(dossier):
                    if fichier.startswith("Table_externes_xH-raw"):
                        ancien_chemin = os.path.join(dossier, fichier)
                        nouveau_chemin = os.path.join(dossier, filename)

                        # Renommer le fichier
                        os.rename(ancien_chemin, nouveau_chemin)

                liste_fichiers.append(filename)

            except (TimeoutException, NoSuchElementException):
                print("Le bouton de téléchargement n'est pas présent ou n'est pas cliquable.")
                
        return liste_fichiers

    except Exception as e:
        print("Erreur pendant le téléchargement :", e)
        raise  

    finally:
        driver.quit()
    
if __name__ == "__main__":
    download_data()
    
   