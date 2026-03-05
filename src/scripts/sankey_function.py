from operator import eq

import pandas as pd
import plotly.graph_objects as go
from collections import Counter
from .colors import colors
from datetime import datetime
import time

start_time = time.time()

def sankey (df, sankey_direction=1 , target="CaptureScene", nb_flux_1=6, nb_flux_2=8, nb_flux_3=10, user_range=[0,100], drop_bouclage=False, drop_others=False, flows_details=False, start_date=None, end_date=None, show_params=True):
    if start_date and end_date:
        start_obj = datetime.strptime(str(start_date), "%Y-%m-%d")  
        start_s = int(start_obj.timestamp() * 1000)  
        end_obj = datetime.strptime(str(end_date), "%Y-%m-%d")  
        end_s = int(end_obj.timestamp() * 1000) 
        df = df[(df['timestamp'] >= start_s) & (df['timestamp'] <= end_s)].copy()
        
    ## Quantile utilisateurs
    users = df.groupby('user.hash').size().reset_index(name='event_count').sort_values(by='event_count',ascending=False)
    start_idx = int(len(users)*(0.01*user_range[0]))
    end_idx = int(len(users)*(0.01*user_range[1]))
    top_users = users.iloc[start_idx:end_idx]

    df = df[df['user.hash'].isin(top_users['user.hash'])].copy()

    df = df.sort_values(['user.hash', 'timestamp']).reset_index(drop=True)
    
    ##Indexation des événements cibles
    event= target
    ####Opti code
    #event_indices_old = [(row["user.hash"], idx) for idx, row in df.iterrows() if row["label"] == event]
    event_rows = df[df["label"] == event]
    event_indices = list(zip(event_rows["user.hash"], event_rows.index)) 
   
    if event_indices == []:
        return None

    else:
        if sankey_direction == 1 : 
            sequences = []
            for user_hash, idx in event_indices:
                liste_seq = df.loc[idx:idx + 3, "label"].tolist() 
                if len(liste_seq) >= 4:
                    path = [liste_seq [0],f"{liste_seq[1]}_1", f"{liste_seq[2]}_2", f"{liste_seq[3]}_3", user_hash]
                    sequences.append(path)
                elif len(liste_seq) == 3:
                    path = [liste_seq [0],f"{liste_seq[1]}_1", f"{liste_seq[2]}_2", user_hash]
                    sequences.append(path)
                elif len(liste_seq) == 2:
                    path = [liste_seq [0],f"{liste_seq[1]}_1", user_hash]
                    sequences.append(path)
                else:
                    path = [liste_seq [0], user_hash]
                    sequences.append(path)
            
            ## N+1
            transitions_p1 = [(seq[0], seq[1]) for seq in sequences]

            if flows_details:
                drop_others = True

                transition_counts_p1 = Counter(transitions_p1).most_common(nb_flux_1)
                labels_p1_split = [inner_tuple[1] for inner_tuple, value in transition_counts_p1]

                transitions_p1_split = []
                for seq in sequences :
                    if seq[1] in labels_p1_split and len(seq) >= 2:
                        transitions_p1_split.append((seq[0], seq[1], seq[4]))
                
                ## Retirer bouclage
                if drop_bouclage:
                    transitions_p1_split = [tuple(t) for t in transitions_p1_split if event not in t[1]]
                
                transition_counts_p1 = Counter(transitions_p1_split).most_common(150)

            else : 
                if drop_bouclage:
                    transitions_p1 = [tuple(t) for t in transitions_p1 if event not in t[1]]
                    
                transition_counts_p1 = Counter(transitions_p1).most_common(nb_flux_1)
                    
                transition_counts_p1= [((inner_tuple[0], *inner_tuple[1:]), value) for inner_tuple, value in transition_counts_p1]

            ## Flux others
            total_flow = (df["label"] == event).sum()
            flows = sum([value for inner_tuple, value in transition_counts_p1])
            flow_others = total_flow - flows
            
            labels_p1 = [inner_tuple[1] for inner_tuple, value in transition_counts_p1]

            if flow_others > 0 and drop_others == False:
                transition_counts_p1.append((( event,"Others"), flow_others))    

            ## N+2
            transitions_p2 = []

            for seq in sequences:
                if len(seq) >= 3:
                    transitions_p2.append((seq[1], seq[2]))
            transition_counts_p2 = Counter(transitions_p2).most_common(50)
            transition_counts_p2 = [((inner_tuple[0], inner_tuple[1]), value) for inner_tuple, value in transition_counts_p2]

            filtered_transition_counts_p2 = [
                ((x, y), count)
                for (x, y), count in transition_counts_p2
                if x in labels_p1
            ]
            filtered_transition_counts_p2 = filtered_transition_counts_p2[:nb_flux_2]
            """labels_p2_split_left = [inner_tuple[0] for inner_tuple, value in filtered_transition_counts_p2]
            labels_p2_split_right = [inner_tuple[1] for inner_tuple, value in filtered_transition_counts_p2]
            
            transitions_p2_split = []
            for seq in sequences :
                if seq[1] in labels_p2_split_left and seq[2] in labels_p2_split_right :
                    transitions_p2_split.append((seq[1], seq[2], seq[4]))
            
            transition_counts_p2_split = Counter(transitions_p2_split).most_common(100)"""
        
            labels_p2 = [inner_tuple[1] for inner_tuple, value in filtered_transition_counts_p2]
                
            ## N+3
            transitions_p3 = []
            for seq in sequences:
                if len(seq) >= 4:
                    transitions_p3.append((seq[2], seq[3]))
            transition_counts_p3 = Counter(transitions_p3).most_common(100)

            filtered_transition_counts_p3 = [
                ((x, y), count)
                for (x, y), count in transition_counts_p3
                if x in labels_p2
            ]
            filtered_transition_counts_p3 = filtered_transition_counts_p3[:nb_flux_3]

            transition_counts = transition_counts_p1 + filtered_transition_counts_p2 + filtered_transition_counts_p3
        
        else:
            sequences = []
            for user_hash, idx in event_indices:
                liste_seq = df.loc[idx-3:idx, "label"].tolist() 
                if len(liste_seq) >= 4:
                    path = [f"{liste_seq[0]}_3", f"{liste_seq[1]}_2", f"{liste_seq[2]}_1", liste_seq [3], user_hash]
                    sequences.append(path)
                elif len(liste_seq) == 3:
                    path = [f"{liste_seq[1]}_2", f"{liste_seq[2]}_1", liste_seq [3], user_hash]
                    sequences.append(path)
                elif len(liste_seq) == 2:
                    path = [f"{liste_seq[2]}_1", liste_seq [3], user_hash]
                    sequences.append(path)
                else:
                    path = [liste_seq [0], user_hash]
                    sequences.append(path)

            ## N-1
            transitions_n1 = []
            for seq in sequences:
                    transitions_n1.append((seq[2], seq[3]))
            
            if flows_details:
                drop_others = True
                transition_counts_n1 = Counter(transitions_n1).most_common(nb_flux_1)
                
                labels_n1_split = [inner_tuple[0] for inner_tuple, value in transition_counts_n1]
                
                transitions_n1_split = []
                for seq in sequences :
                    if seq[2] in labels_n1_split and len(seq) >= 2:
                        transitions_n1_split.append((seq[2], seq[3], seq[4]))
            
                ## Retirer bouclage
                if drop_bouclage:
                    transitions_n1_split = [tuple(t) for t in transitions_n1_split if event not in t[0]]
                
                transition_counts_n1 = Counter(transitions_n1_split).most_common(150)
            
            else : 
                if drop_bouclage:
                    transitions_n1 = [tuple(t) for t in transitions_n1 if event not in t[0]]
                    
                transition_counts_n1 = Counter(transitions_n1).most_common(nb_flux_1)
                    
                transition_counts_n1= [((inner_tuple[0], *inner_tuple[1:]), value) for inner_tuple, value in transition_counts_n1]
            
            total_flow = (df["label"] == event).sum()
            flows = sum([value for inner_tuple, value in transition_counts_n1])
            flow_others = total_flow - flows

            labels_n1 = [inner_tuple[0] for inner_tuple, value in transition_counts_n1]
            if flow_others > 0 and drop_others == False:
                transition_counts_n1.append((( "Others", event), flow_others))    
                labels_n1.append("Others")
            
            ## N-2
            transitions_n2 = []
            for seq in sequences:
                if len(seq) >= 3:
                    transitions_n2.append((seq[1], seq[2]))

            transition_counts_n2 = Counter(transitions_n2).most_common(100)
            transition_counts_n2 = [((inner_tuple[0], inner_tuple[1]), value) for inner_tuple, value in transition_counts_n2]

            filtered_transition_counts_n2 = [
                ((x, y), count)
                for (x, y), count in transition_counts_n2
                if y in labels_n1
            ]
            filtered_transition_counts_n2 = filtered_transition_counts_n2[:nb_flux_2]
            labels_n2 = [inner_tuple[0] for inner_tuple, value in filtered_transition_counts_n2]
            ## N-3
            transitions_n3 = []
            for seq in sequences:
                if len(seq) >= 4:
                    transitions_n3.append((seq[0], seq[1]))

            transition_counts_n3 = Counter(transitions_n3).most_common(100)
            transition_counts_n3 = [((inner_tuple[0], inner_tuple[1]), value) for inner_tuple, value in transition_counts_n3]

            filtered_transition_counts_n3 = [
                ((x, y), count)
                for (x, y), count in transition_counts_n3
                if y in labels_n2
            ]

            filtered_transition_counts_n3 = filtered_transition_counts_n3[:nb_flux_3]
            transition_counts = filtered_transition_counts_n2 + transition_counts_n1 + filtered_transition_counts_n3

        transition_counts = sorted(transition_counts, key=lambda x: x[1], reverse=True)
        print(transition_counts)
        ## Structuration données
       
        # Utilisez une liste et un ensemble pour éviter les doublons tout en conservant l'ordre
        seen = set()
        all_labels = []
        for (transition, count) in transition_counts:
            for label in transition:
                if not (len(label) == 64 and label.isalnum()) and label not in seen:
                    seen.add(label)
                    all_labels.append(label)
        print(all_labels)

        def order_key(label):
            if label == target:
                return 0
            elif "Others" in label:
                return 1
            elif "_1" in label:
                return 2
            elif "_2" in label:
                return 3
            elif "_3" in label:
                return 4
            else:
                return 5

        all_labels = sorted(all_labels, key=order_key)

        label_to_index = {label: i for i, label in enumerate(all_labels)}

        df_sankey = pd.DataFrame({
            "source": [label_to_index[transition[0]] for transition, count in transition_counts],       
            "target": [label_to_index[transition[1]] for transition, count in transition_counts],
            "value": [count for transition, count in transition_counts]
        })

        ## Ajout du label comptage
        node_values = {}
        for i, label in enumerate(all_labels):
            inflow = df_sankey[df_sankey["target"] == i]["value"].sum()
            outflow = df_sankey[df_sankey["source"] == i]["value"].sum()
            total = max(inflow, outflow)
            node_values[i] = total

        counted_label = [f"{all_labels[i]} ({node_values.get(i, 0)})" for i in range(len(all_labels))]
        # TRIER les flux en desc
        #sorted_data = sorted(counted_label, key=tri_key)

        # Calcul nb de noeuds par étape
        nb_noeuds_1 = sum(1 for label in all_labels if "_1" in label)
        nb_noeuds_2 = sum(1 for label in all_labels if "_2" in label)
        nb_noeuds_3 = sum(1 for label in all_labels if "_3" in label) 

        ##Gestion couleurs 
        node_colors = [
            "rgba(245, 100, 163, 0.8)" if "Others" in l else colors[i]
            for i, l in enumerate(counted_label)
        ]
        
        ## Placement des noeuds
        x_positions = [None] * len(counted_label)
        y_positions = [None] * len(counted_label)
        
        def compute_y_params(nb_noeuds):
            y_start = 0.5 if nb_noeuds == 1 else 0.01
            y_step = (1 - 0.05) / max(nb_noeuds - 1, 1)
            return y_start, y_step


        y_start_1, y_step_1 = compute_y_params(nb_noeuds_1)
        y_start_2, y_step_2 = compute_y_params(nb_noeuds_2)
        y_start_3, y_step_3 = compute_y_params(nb_noeuds_3)

        y_current_1, y_current_2, y_current_3 = y_start_1, y_start_2, y_start_3

        if sankey_direction==1 :
            for i, label in enumerate(counted_label):
                clean_label = label.split(" (")[0]      
                if i == 0: 
                    x_positions[i] = 0.01
                    y_positions[i] = 0.5

                elif "_1" in clean_label:
                    x_positions[i] = 0.3
                    y_positions[i] = y_current_1
                    y_current_1 += y_step_1

                elif "_2" in clean_label:
                    x_positions[i] = 0.6
                    y_positions[i] = y_current_2
                    y_current_2 += y_step_2

                elif "_3" in clean_label:
                    x_positions[i] = 0.98
                    y_positions[i] = y_current_3
                    y_current_3 += y_step_3

                elif "Others" in clean_label:
                    x_positions[i] = 0.15
                    y_positions[i] = 0.01

            
            link_colors = [node_colors[tgt] for tgt in df_sankey["target"]]

        else : 
            for i, label in enumerate(counted_label):
                clean_label = label.split(" (")[0]      
                if i == 0:
                    x_positions[i] = 0.99
                    y_positions[i] = 0.5
                elif "_1" in clean_label:
                    x_positions[i] = 0.7
                    y_positions[i] = y_current_1
                    y_current_1 += y_step_1
                elif "_2" in clean_label:
                    x_positions[i] = 0.4
                    y_positions[i] = y_current_2
                    y_current_2 += y_step_2
                elif "_3" in clean_label:
                    x_positions[i] = 0.02
                    y_positions[i] = y_current_3
                    y_current_3 += y_step_3
                elif "Others" in clean_label :
                    x_positions[i] = 0.9 
                    y_positions[i] = 0.05
                

                link_colors = [node_colors[src] for src in df_sankey["source"]]

        # Traçage de la figure        
        if flows_details == True:
            pad_auto = 100
        else:
            pad_auto = 30

        fig = go.Figure(go.Sankey(
            node=dict(
                pad=pad_auto,
                thickness=15,
                label=counted_label,
                color=node_colors,
                x=x_positions,
                y=y_positions,
            ),
            link=dict(
                source=df_sankey['source'],
                target=df_sankey['target'],
                value=df_sankey['value'],
                color=link_colors,
            #  customdata=df_sankey['source'],
            #  hovertemplate="Custom: %{customdata}<br>Value: %{value}<extra></extra>"
            )   
        )) 

         # Gestion des paramètres d'affichage
        if show_params:
            height_custom = 450
        else:
            height_custom = 600

        fig.update_layout(
            font=dict(color='white', size=14),
            height = height_custom,
        )

        ## Couleur des labels 
        fig.update_traces(textfont=dict(color="black", size=14))

        return(fig)

"""
df= pd.read_csv("data/3DStory/final_dataset.csv")

first_timestamp = df['timestamp'].min()
timestamp_sec = first_timestamp / 1000.0
start_obj = datetime.fromtimestamp(timestamp_sec)
start_str = start_obj.strftime("%Y-%m-%d")

last_timestamp = df['timestamp'].max()
timestamp_sec = last_timestamp / 1000.0
end_obj = datetime.fromtimestamp(timestamp_sec)
end_str = end_obj.strftime("%Y-%m-%d")

fig, x_positions, y_positions = sankey (df, sankey_direction=1 , target="UNDO", nb_flux_1=4, nb_flux_2=6, nb_flux_3=8, user_range=[58,100], start_date= start_str, end_date= end_str)
fig.show()

end_time = time.time()
duration = end_time - start_time
#print(duration)
"""
