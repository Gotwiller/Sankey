from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import time
from functions.timerange_generator import generate_time_ranges, format_filename_from_range
from dotenv import load_dotenv
from cryptography.fernet import Fernet

def download_data(app, date_min, date_max, delta_range_hours=24):
    apps = ["xH", "3DStory"]
    if app not in apps:
        raise ValueError(f"App must be one of {apps}")
    # Configuration du dossier de téléchargement
    load_dotenv()
    project_path = os.getenv("PROJECT_PATH")
    key = os.getenv("ENCRYPTION_KEY")
    cipher_suite = Fernet(key)
    download_dir = os.path.join(project_path, "extract_auto", "Downloads", app)

    with open(os.path.join(project_path, "extract_auto", "functions","pw.enc"), 'rb') as f:
        encrypted_pw = f.read()

    username = "gmx3"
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
        input_password.send_keys(cipher_suite.decrypt(encrypted_pw).decode())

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
            driver.get(f"https://analytics.3dexperience.3ds.com/kbn/app/visualize?ticket=ST-5838356-0ER9fOW9Q95im04eK0CV-dsext001#/edit/81f58410-4c24-11f0-88f9-ad03bcdf7af4?_g=(filters:!(),refreshInterval:(pause:!t,value:0),time:({date}))&_a=(filters:!(('$state':(store:appState),meta:(alias:!n,disabled:!t,index:wa_event,key:query,negate:!f,type:custom,value:'%7B%22bool%22:%7B%22minimum_should_match%22:1,%22should%22:%5B%7B%22match%22:%7B%22user.hash%22:%22114774f056bf0136a8272fa2fd411875c3676459d733d41af5f5685efd3524e1%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%2280fd604eb4672ea029b227f49e5010bd92b60377ba50a5b840c8dd9c0dd3ca6d%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%227d49b211d9c6fcc77a18f2fa06ff194a66a8d95d1d7f9ace0a3483acdfb7a7ce%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%2222447891d4d0dffb123a03d241fccfa30167328f53b122298a922196f1f6beb9%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%2259856d9ce7a625bafe4299e6e846ebf3e757869951c98ad99b043db40301d246%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%22a3dddc4b95932d704b1ebf140b7342145f90181a475fb8ce6e16a9e5720a1453%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%22483515e49de7f1dfea52a7946b519e20073545e9e2625aaf9df135a308a37b6c%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%2287caa0572c7d0e1b370bd5c38561e0960df4a757526363a4d7400c1017319163%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%22b1293cc140b1e86269f80543fc4a2ffb49f4fe8aaaca88796378a898af588a88%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%225bc3d48cf5ae2cb87b40b7ace09bca93982d836897ddb709651d316ce7ca0fa6%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%22058ca58341b591268dca78a1472be1f59fcc21f5270733273f6d3e73ce3061e2%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%226962160ef7741abfac4017b7c58a0156195c3e1b1bbe5fac9d53e876fc35ab62%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%229f310ac34ab6f3249b13b61acfad09aa1e0dc529d4ea419173c9a49741b84804%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%22df3f391d075c1cbb5dabf0c35dc520bea0555556982ddd8cb7cb84f62999699e%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%22c9bbdfc4192427890db2206d811c69b3203891e502c2bdb84666bf1d0426c3ff%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%22eea3ebcea0126b8275e5fd59522ac4a688e97a0182747e1f1773b728eb304fb9%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%220624886834d0248ad5b3d4e73ad53d0cf3ee811301e64dd14cc9e70a7fe0d683%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%221f05b7a6a5e42746ee4dc3b3b6bab93e1bff50adc9ec9f46a18809561049baec%22%7D%7D,%7B%22match%22:%7B%22user.hash%22:%222fb1ce10c69f7e2ab430d4740ef86e2bf215e0550ff93f012df59ed1813c7e88%22%7D%7D%5D%7D%7D'),query:(bool:(minimum_should_match:1,should:!((match:(user.hash:'114774f056bf0136a8272fa2fd411875c3676459d733d41af5f5685efd3524e1')),(match:(user.hash:'80fd604eb4672ea029b227f49e5010bd92b60377ba50a5b840c8dd9c0dd3ca6d')),(match:(user.hash:'7d49b211d9c6fcc77a18f2fa06ff194a66a8d95d1d7f9ace0a3483acdfb7a7ce')),(match:(user.hash:'22447891d4d0dffb123a03d241fccfa30167328f53b122298a922196f1f6beb9')),(match:(user.hash:'59856d9ce7a625bafe4299e6e846ebf3e757869951c98ad99b043db40301d246')),(match:(user.hash:a3dddc4b95932d704b1ebf140b7342145f90181a475fb8ce6e16a9e5720a1453)),(match:(user.hash:'483515e49de7f1dfea52a7946b519e20073545e9e2625aaf9df135a308a37b6c')),(match:(user.hash:'87caa0572c7d0e1b370bd5c38561e0960df4a757526363a4d7400c1017319163')),(match:(user.hash:b1293cc140b1e86269f80543fc4a2ffb49f4fe8aaaca88796378a898af588a88)),(match:(user.hash:'5bc3d48cf5ae2cb87b40b7ace09bca93982d836897ddb709651d316ce7ca0fa6')),(match:(user.hash:'058ca58341b591268dca78a1472be1f59fcc21f5270733273f6d3e73ce3061e2')),(match:(user.hash:'6962160ef7741abfac4017b7c58a0156195c3e1b1bbe5fac9d53e876fc35ab62')),(match:(user.hash:'9f310ac34ab6f3249b13b61acfad09aa1e0dc529d4ea419173c9a49741b84804')),(match:(user.hash:df3f391d075c1cbb5dabf0c35dc520bea0555556982ddd8cb7cb84f62999699e)),(match:(user.hash:c9bbdfc4192427890db2206d811c69b3203891e502c2bdb84666bf1d0426c3ff)),(match:(user.hash:eea3ebcea0126b8275e5fd59522ac4a688e97a0182747e1f1773b728eb304fb9)),(match:(user.hash:'0624886834d0248ad5b3d4e73ad53d0cf3ee811301e64dd14cc9e70a7fe0d683')),(match:(user.hash:'1f05b7a6a5e42746ee4dc3b3b6bab93e1bff50adc9ec9f46a18809561049baec')),(match:(user.hash:'2fb1ce10c69f7e2ab430d4740ef86e2bf215e0550ff93f012df59ed1813c7e88')))))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.app.name,negate:!f,params:(query:xHighlight),type:phrase),query:(match_phrase:(wa.event.app.name:xHighlight))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:source.is_internal_ip,negate:!f,params:(query:!f),type:phrase),query:(match_phrase:(source.is_internal_ip:!f))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.label,negate:!t,params:(query:graphicCard),type:phrase),query:(match_phrase:(wa.event.label:graphicCard))),('$state':(store:appState),meta:(alias:!n,disabled:!f,index:wa_event,key:wa.event.label,negate:!t,params:(query:'3d_loading_completion'),type:phrase),query:(match_phrase:(wa.event.label:'3d_loading_completion')))),linked:!f,query:(language:kuery,query:''),uiState:(vis:(columnsWidth:!((colIndex:3,width:283.5),(colIndex:1,width:234.625),(colIndex:0,width:234.46875),(colIndex:2,width:298),(colIndex:4,width:128.40625),(colIndex:5,width:168)),sortColumn:(colIndex:0,direction:desc))),vis:(aggs:!((enabled:!t,id:'1',params:(),schema:metric,type:count),(enabled:!t,id:'5',params:(customLabel:timestamp,field:event._start_seconds,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:12000),schema:bucket,type:terms),(enabled:!t,id:'2',params:(customLabel:label,field:wa.event.label,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'6',params:(field:user.hash,missingBucket:!f,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:100),schema:bucket,type:terms),(enabled:!t,id:'8',params:(customLabel:pd1,field:wa.event.personal_dimension.pd1,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:300),schema:bucket,type:terms),(enabled:!t,id:'12',params:(customLabel:Action,field:wa.event.action,missingBucket:!t,missingBucketLabel:NaN,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms),(enabled:!t,id:'9',params:(customLabel:pd20,field:wa.event.personal_dimension.pd20,missingBucket:!t,missingBucketLabel:Missing,order:desc,orderBy:'1',otherBucket:!f,otherBucketLabel:Other,size:500),schema:bucket,type:terms)),params:(perPage:10,percentageCol:'',row:!f,showMetricsAtAllLevels:!f,showPartialRows:!f,showTotal:!f,totalFunc:sum),title:Table_externes_xH,type:table))")
            time.sleep(5)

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

        return liste_fichiers

    except Exception as e:
        print("Erreur pendant le téléchargement :", e)
        raise  

    finally:
        driver.quit()
    
if __name__ == "__main__":
    download_data()
    
   