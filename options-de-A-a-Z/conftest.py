# Permet de lancer pytest depuis ce dossier OU depuis la racine du dépôt parent.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
