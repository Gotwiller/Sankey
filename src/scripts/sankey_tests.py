import pandas as pd
import plotly.graph_objects as go
from collections import Counter
from colors import colors
from datetime import datetime
import time

# --- Début du script ---
start_time = time.time()

# Chargement des données
df = pd.read_csv("data/3DStory/final_dataset.csv")

# Conversion des timestamps de début et fin
first_timestamp = df['timestamp'].min()
timestamp_sec = first_timestamp / 1000.0
start_obj = datetime.fromtimestamp(timestamp_sec)
start_str = start_obj.strftime("%Y-%m-%d")

last_timestamp = df['timestamp'].max()
timestamp_sec = last_timestamp / 1000.0
end_obj = datetime.fromtimestamp(timestamp_sec)
end_str = end_obj.strftime("%Y-%m-%d")

# Filtrage par date
start_s = int(datetime.strptime(start_str, "%Y-%m-%d").timestamp() * 1000)
end_s = int(datetime.strptime(end_str, "%Y-%m-%d").timestamp() * 1000)
df = df[(df['timestamp'] >= start_s) & (df['timestamp'] <= end_s)].copy()

# Quantile utilisateurs
users = df.groupby('user.hash').size().reset_index(name='event_count').sort_values(by='event_count', ascending=False)
start_idx = int(len(users) * (0.01 * 58))  # user_range=[58,100]
end_idx = int(len(users) * (0.01 * 100))
top_users = users.iloc[start_idx:end_idx]
df = df[df['user.hash'].isin(top_users['user.hash'])].copy()
df = df.sort_values(['user.hash', 'timestamp']).reset_index(drop=True)

# Paramètres
event = "UNDO"
sankey_direction = 1
nb_flux_1 = 2
nb_flux_2 = 2
nb_flux_3 = 2
drop_bouclage = False
drop_others = False
flows_details = False
show_params = True

# Récupération des indices de l'événement cible
event_rows = df[df["label"] == event]
event_indices = list(zip(event_rows["user.hash"], event_rows.index))

# Construction des séquences
sequences = []
for user_hash, idx in event_indices:
    liste_seq = df.loc[idx:idx + 3, "label"].tolist()
    if len(liste_seq) >= 4:
        path = [liste_seq[0], f"{liste_seq[1]}_1", f"{liste_seq[2]}_2", f"{liste_seq[3]}_3", user_hash]
        sequences.append(path)
    elif len(liste_seq) == 3:
        path = [liste_seq[0], f"{liste_seq[1]}_1", f"{liste_seq[2]}_2", user_hash]
        sequences.append(path)
    elif len(liste_seq) == 2:
        path = [liste_seq[0], f"{liste_seq[1]}_1", user_hash]
        sequences.append(path)
    else:
        path = [liste_seq[0], user_hash]
        sequences.append(path)

# N+1
transitions_p1 = [(seq[0], seq[1]) for seq in sequences]
if drop_bouclage:
    transitions_p1 = [tuple(t) for t in transitions_p1 if event not in t[1]]
transition_counts_p1 = Counter(transitions_p1).most_common(nb_flux_1)
transition_counts_p1 = [((inner_tuple[0], *inner_tuple[1:]), value) for inner_tuple, value in transition_counts_p1]

# Flux "Others"
total_flow = (df["label"] == event).sum()
flows = sum([value for inner_tuple, value in transition_counts_p1])
flow_others = total_flow - flows
labels_p1 = [inner_tuple[1] for inner_tuple, value in transition_counts_p1]
if "Others" not in labels_p1 and drop_others == False:
    transition_counts_p1.append(((event, "Others"), flow_others))

# N+2
transitions_p2 = [(seq[1], seq[2]) for seq in sequences]
transition_counts_p2 = Counter(transitions_p2).most_common(50)
transition_counts_p2 = [((inner_tuple[0], inner_tuple[1]), value) for inner_tuple, value in transition_counts_p2]
filtered_transition_counts_p2 = [
    ((x, y), count)
    for (x, y), count in transition_counts_p2
    if x in labels_p1
][:nb_flux_2]
labels_p2 = [inner_tuple[1] for inner_tuple, value in filtered_transition_counts_p2]

# N+3
transitions_p3 = [(seq[2], seq[3]) for seq in sequences]
transition_counts_p3 = Counter(transitions_p3).most_common(100)
filtered_transition_counts_p3 = [
    ((x, y), count)
    for (x, y), count in transition_counts_p3
    if x in labels_p2
][:nb_flux_3]

# Aggregation des transitions
transition_counts = transition_counts_p1 + filtered_transition_counts_p2 + filtered_transition_counts_p3

# Structuration des données
all_labels = sorted(set(
    label for (transition, count) in transition_counts
    for label in transition
    if not (len(label) == 64 and label.isalnum())
))





# Mettre target au début de la liste
target_index = [i for i, label in enumerate(all_labels) if label == event]
if target_index:
    target_label = all_labels.pop(target_index[0])  # Prendre le premier index trouvé

# Séparer les labels selon leur suffixe
labels_1 = [label for label in all_labels if label.endswith("_1")]
labels_2 = [label for label in all_labels if label.endswith("_2")]
labels_3 = [label for label in all_labels if label.endswith("_3")]
others = [label for label in all_labels if not (label.endswith(("_1", "_2", "_3")))]

all_labels = []
if target_label is not None:
    all_labels.append(target_label)
all_labels.extend(others)
all_labels.extend(labels_1)
all_labels.extend(labels_2)
all_labels.extend(labels_3)






label_to_index = {label: i for i, label in enumerate(all_labels)}

# DataFrame Sankey
df_sankey = pd.DataFrame({
    "source": [label_to_index[transition[0]] for transition, count in transition_counts],
    "target": [label_to_index[transition[1]] for transition, count in transition_counts],
    "value": [count for transition, count in transition_counts]
})

# Valeurs des nœuds
node_values = {}
for i, label in enumerate(all_labels):
    inflow = df_sankey[df_sankey["target"] == i]["value"].sum()
    outflow = df_sankey[df_sankey["source"] == i]["value"].sum()
    total = max(inflow, outflow)
    node_values[i] = total
    
# Labels avec comptage
counted_label = [f"{all_labels[i]} ({node_values.get(i, 0)})" for i in range(len(all_labels))]

# Nombre de nœuds par étape
nb_noeuds_1 = sum(1 for label in all_labels if "_1" in label)
nb_noeuds_2 = sum(1 for label in all_labels if "_2" in label)
nb_noeuds_3 = sum(1 for label in all_labels if "_3" in label)

# Couleurs des nœuds
node_colors = [
    "rgba(245, 100, 163, 0.8)" if "Others" in l else colors[i]
    for i, l in enumerate(counted_label)
]

# Placement des nœuds
x_positions = [None] * len(counted_label)
y_positions = [None] * len(counted_label)
y_start = 0.01
has_others = "Others" in all_labels
if has_others:
    y_step_1 = (1 - 0.05) / (nb_noeuds_1 + 1)
    y_step_2 = (1 - 0.05) / (nb_noeuds_2 + 1)
    y_step_3 = (1 - 0.05) / (nb_noeuds_3 + 1)
else:
    y_step_1 = (1 - 0.05) / nb_noeuds_1
    y_step_2 = (1 - 0.05) / nb_noeuds_2
    y_step_3 = (1 - 0.05) / nb_noeuds_3

y_current_1, y_current_2, y_current_3 = y_start, y_start, y_start

for i, label in enumerate(counted_label):
    if "Others" in label:
        x_positions[i] = 0.3
        y_positions[i] = 0.01
    elif "_1" in label:
        x_positions[i] = 0.3
        y_current_1 += y_step_1
        y_positions[i] = y_current_1
    elif "_2" in label:
        x_positions[i] = 0.6
        y_current_2 += y_step_2
        y_positions[i] = y_current_2
    elif "_3" in label:
        x_positions[i] = 0.98
        y_current_3 += y_step_3
        y_positions[i] = y_current_3
    else:
        x_positions[i] = 0.01
        y_positions[i] = 0.5

# Couleurs des liens
link_colors = [node_colors[tgt] for tgt in df_sankey["target"]]

# Traçage de la figure
pad_auto = 30 if not flows_details else 100
height_custom = 450 if show_params else 600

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
    )
))

fig.update_layout(
    font=dict(color='white', size=14),
    height=height_custom,
)
fig.update_traces(textfont=dict(color="black", size=14))

# Affichage des variables clés
print("\n--- DIAGNOSTIC ---")
print("Labels :", counted_label)
print("x_positions :", x_positions)
print("y_positions :", y_positions)
print("DataFrame Sankey :\n", df_sankey.head())

# Affichage de la figure
fig.show()

# Temps d'exécution
end_time = time.time()
duration = end_time - start_time
print(f"\nTemps d'exécution : {duration:.2f} secondes")
