import networkx as nx
import matplotlib.pyplot as plt
import PySimpleGUI as sg
from collections import deque

# Génère les mouvements possibles à partir d'un état donné
def generer_mouvements(etat):
    mouvements = []
    for i in range(len(etat)):
        if etat[i] == 'B':
            # Avancer vers la droite
            if i + 1 < len(etat) and etat[i + 1] == 'X':
                nouvel_etat = etat[:i] + 'X' + 'B' + etat[i + 2:]
                mouvements.append(nouvel_etat)
            # Sauter par-dessus un mouton noir vers la droite
            if i + 2 < len(etat) and etat[i + 1] == 'N' and etat[i + 2] == 'X':
                nouvel_etat = etat[:i] + 'X' + etat[i + 1] + 'B' + etat[i + 3:]
                mouvements.append(nouvel_etat)
        elif etat[i] == 'N':
            # Avancer vers la gauche
            if i - 1 >= 0 and etat[i - 1] == 'X':
                nouvel_etat = etat[:i - 1] + 'N' + 'X' + etat[i + 1:]
                mouvements.append(nouvel_etat)
            # Sauter par-dessus un mouton blanc vers la gauche
            if i - 2 >= 0 and etat[i - 1] == 'B' and etat[i - 2] == 'X':
                nouvel_etat = etat[:i - 2] + 'N' + etat[i - 1] + 'X' + etat[i + 1:]
                mouvements.append(nouvel_etat)
    return mouvements

# Construit le graphe des états et des mouvements possibles
def construire_graphe(etat_initial, M):
    G = nx.DiGraph() 
    etat_final = 'N' * M + 'X' + 'B' * M

    visites = set([etat_initial]) # liste élement unique 
    file = deque([etat_initial]) # liste double-ended

    while file:
        etat_courant = file.popleft()
        mouvements = generer_mouvements(etat_courant)
        for mouvement in mouvements:
            if mouvement not in visites:
                visites.add(mouvement)
                file.append(mouvement)
                G.add_edge(etat_courant, mouvement)
                print(f"Ajouté transition: {etat_courant} -> {mouvement}")  # Message de débogage
    
    # Assurer que l'état final est ajouté au graphe s'il n'est pas déjà visité
    if etat_final not in visites:
        G.add_node(etat_final)
        print(f"État final ajouté manuellement : {etat_final}")

    print(f"Nombre total d'états générés : {len(visites)}")
    print(f"État initial : {etat_initial}")
    print(f"État final : {etat_final}")
    print("Exemples d'états générés :")
    for i, etat in enumerate(visites):
        if i < 10:
            print(etat)
    
    return G, etat_initial, etat_final

# Recherche le chemin gagnant à partir de l'état initial dans le graphe
def trouver_chemin_gagnant(G, etat_initial, etat_final):
    try:
        chemin = nx.shortest_path(G, source=etat_initial, target=etat_final) # fonction qui recherche plus court chemin
        print("Chemin trouvé :", chemin)  # Message de débogage
        return chemin
    except nx.NetworkXNoPath:
        print(f"Aucun chemin trouvé entre {etat_initial} et {etat_final}")
        return None
    except nx.NodeNotFound as e:
        print(e)
        return None

# Affiche le chemin gagnant s'il existe
def afficher_chemin_gagnant(chemin_gagnant):
    if chemin_gagnant:
        return "\n".join([f"Étape {i + 1}: {etat}" for i, etat in enumerate(chemin_gagnant)])
    else:
        return "Aucun chemin gagnant trouvé."

# Dessine le graphe et met en évidence le chemin
def dessiner_graphe(G, chemin):
    pos = nx.spring_layout(G, seed=42) # fonction qui calcule les positions des noeuds
    fig, ax = plt.subplots(figsize=(16, 12)) #fonction qui combine la création d'une figure et les axes
    nx.draw(G, pos, ax=ax, node_color='lightgray', edge_color='lightgray', with_labels=True, node_size=500, font_size=10) # Labels : étiquettes
    
    if chemin:
        aretes_chemin = list(zip(chemin, chemin[1:])) # fonction zip : pour créer des tuples 
        nx.draw_networkx_nodes(G, pos, nodelist=chemin, node_color='yellow', ax=ax)
        nx.draw_networkx_nodes(G, pos, nodelist=[chemin[0]], node_color='red', ax=ax)
        nx.draw_networkx_nodes(G, pos, nodelist=[chemin[-1]], node_color='blue', ax=ax)
        nx.draw_networkx_edges(G, pos, edgelist=aretes_chemin, edge_color='black', width=2, ax=ax)
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=10) # dessine les étiquettes des noeuds 
    
    plt.axis('off')
    plt.show()

# Interface utilisateur avec PySimpleGUI
def resoudre_jeu_avec_gui():
    layout = [
        [sg.Text("Entrez l'état initial du jeu ")],
        [sg.InputText(key='-ETAT-')],
        [sg.Text("Nombre de moutons (M) :"), sg.InputText(key='-MOUTONS-')],
        [sg.Button('Résoudre')],
        [sg.Output(size=(60, 10))]
    ]

    window = sg.Window('Stratégies de Jeux par les Graphes', layout)

    while True:
        event, values = window.read()
        if event == sg.WINDOW_CLOSED:
            break
        elif event == 'Résoudre':
            try:
                M = int(values['-MOUTONS-'])
                etat_initial = values['-ETAT-'].upper()
                if len(etat_initial) != 2 * M + 1:
                    sg.popup_error("L'état initial doit avoir la longueur correcte pour le nombre de moutons spécifié.")
                    continue
                if etat_initial.count('B') != M or etat_initial.count('N') != M or etat_initial.count('X') != 1:
                    sg.popup_error("L'état initial doit contenir exactement M 'B', M 'N', et un 'X'.")
                    continue

                G, etat_depart, etat_fin = construire_graphe(etat_initial, M)
                print(f"État final : {etat_fin}")
                chemin_gagnant = trouver_chemin_gagnant(G, etat_depart, etat_fin)
                print(afficher_chemin_gagnant(chemin_gagnant))
                if chemin_gagnant:
                    dessiner_graphe(G, chemin_gagnant)
            except ValueError:
                sg.popup_error("Veuillez entrer un nombre entier valide pour les moutons.")

    window.close()

# Utilisation de l'interface graphique
resoudre_jeu_avec_gui()
