"""Met dans le chemin de Python les outils génériques du dépôt de notes BBCF3.0_GGX4_BBTAG_Notes, dont BBCF_Extend
se sert sans les copier : scr_tool.py (skill bbcf-bbscript), texte.py et sprite_bis.py.

Le dépôt de notes est cherché dans la variable d'environnement BBCF_NOTES, sinon à côté de BBCF_Extend
(..\\BBCF3.0_GGX4_BBTAG_Notes). Chaque outil d'ici fait, avant ses imports :

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import notes  # noqa: E402,F401
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.abspath(os.environ.get('BBCF_NOTES') or os.path.join(HERE, '..', '..', 'BBCF3.0_GGX4_BBTAG_Notes'))
SCRIPTS = os.path.join(NOTES, 'skills', 'bbcf-bbscript', 'scripts')

if not os.path.isfile(os.path.join(SCRIPTS, 'scr_tool.py')) or not os.path.isfile(os.path.join(NOTES, 'outils', 'texte.py')):
    sys.exit(f'Dépôt de notes introuvable dans {NOTES} : cloner https://github.com/GibaxLeGrand/BBCF3.0_GGX4_BBTAG_Notes '
             'à côté de BBCF_Extend, ou donner son chemin dans la variable BBCF_NOTES.')

for path in (os.path.join(NOTES, 'outils'), SCRIPTS):
    if path not in sys.path:
        sys.path.insert(1, path)
