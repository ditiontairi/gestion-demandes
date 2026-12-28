import sys
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QStackedLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QHBoxLayout,
    QListWidget,
    QMessageBox,
)
from PyQt5.QtCore import Qt
import CRUD
import re
import io
from datetime import datetime, date

USER = {"name": None, "email": None}

def client():
    app = QApplication(sys.argv)
    w = QWidget()
    w.setWindowTitle("Client")
    w.setFixedSize(400, 400)

    app.setStyleSheet("""
        QWidget { background:#1b1b1b; color:white; font-size:14px; }
        QLineEdit, QTextEdit, QListWidget {
            background:#262626; border:1px solid #3a3a3a;
            border-radius:5px; padding:6px;
        }
        QPushButton {
            background:#333; border-radius:5px; padding:7px;
        }
        QPushButton:hover { background:#444; }
        QListWidget::item { padding:8px; }
        QListWidget::item:selected { background:#505050; }
        
                      
        /* ---- Header ---- */
        #Header {
            background-color: #1f2024;
            padding: 14px;
            font-size: 20px;
            font-weight: 600;
            border-bottom: 1px solid #2b2c31;
        }


        /* ---- Boutons ---- */
        QPushButton {
            background-color: #3C0061;
            border-radius: 8px;
            padding: 10px 14px;
            font-weight: 600;
            color: white;
        }
        QPushButton:hover {
            background-color: #6E00B3;
        }

        /* Boutons du haut */
        .secondary {
            background-color: #2a2b30;
            color: #dddddd;
        }
        .secondary:hover {
            background-color: #3a3b40;
        }
                      
        /* ---- Listes ---- */
        QListWidget {
            background: #1e1f23;
            border: 1px solid #292a2f;
            border-radius: 8px;
            padding: 6px;
        }
        QListWidget::item {
            padding: 10px;
            border-radius: 5px;
        }
        QListWidget::item:selected {
            background: #006eff33;
        }

        /*     ScrollBar     */
        QScrollBar:vertical {
            background: transparent;
            width: 8px;
            margin: 4px;
            border-radius: 4px;
        }

        QScrollBar::handle:vertical {
            background: #3a3b40;
            min-height: 30px;
            border-radius: 4px;
        }

        QScrollBar::handle:vertical:hover {
            background: #4a4b50;
        }

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0px;
        }

        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {
            background: none;
        }
        QListWidget {
        background: #1e1f23;
        border: 1px solid #292a2f;
        border-radius: 8px;
        padding: 6px;
        }
        QListWidget::item {
            padding: 10px;
            border-radius: 5px;
        }
        QListWidget::item:selected {
            background: #006eff33;
        }

        QScrollBar:horizontal {
        background: transparent;
        height: 8px;
        margin: 4px;
        border-radius: 4px;
        }
        QScrollBar::handle:horizontal {
            background: #3a3b40;
            min-width: 30px;
            border-radius: 4px;
        }
        QScrollBar::handle:horizontal:hover {
            background: #4a4b50;
        }
        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {
            width: 0px;
        }
        QScrollBar::add-page:horizontal,
        QScrollBar::sub-page:horizontal {
            background: none;
        }
    """)

    layout = QVBoxLayout(w)

    page = QStackedLayout()
    
    Header = QLabel("Connexion...")
    Header.setObjectName("Header")


    layout.addWidget(Header)
    layout.addLayout(page)


    p1 = QWidget()
    v1 = QVBoxLayout(p1)
    

    u = QLineEdit(); u.setPlaceholderText("Nom utilisateur")
    e = QLineEdit(); e.setPlaceholderText("Email")
    b = QPushButton("Entrer")
    v1.addWidget(u); v1.addWidget(e); v1.addWidget(b)


    p2 = QWidget()
    v2 = QVBoxLayout(p2)
    info = QLabel()
    new = QPushButton("Nouvelle demande")
    showd = QPushButton("Voir mes demandes")
    v2.addWidget(info); v2.addWidget(new); v2.addWidget(showd)


    create = QWidget()
    v3 = QVBoxLayout(create)
    it = QLineEdit(); it.setPlaceholderText("Intitulé")
    dl = QLineEdit(); dl.setPlaceholderText("Deadline")
    te = QTextEdit()
    send = QPushButton("Envoyer")
    cancel = QPushButton("Annuler")
    v3.addWidget(it); v3.addWidget(dl); v3.addWidget(te)
    h = QHBoxLayout(); h.addWidget(send); h.addWidget(cancel)
    v3.addLayout(h)
    create.hide()
    v2.addWidget(create)

    liste = QListWidget()
    liste.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    liste.hide()
    v2.addWidget(liste)

    page.addWidget(p1)
    page.addWidget(p2)

    def user_exists(name, email):
        import io, sys
        old = sys.stdout
        buf = io.StringIO()
        sys.stdout = buf
        CRUD.show_users()
        sys.stdout = old

        for line in buf.getvalue().split("\n"):
            if name in line and email in line:
                return True
        return False

    def enter():
        email_regex = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
        name = u.text().strip()
        mail = e.text().strip()
        if not name or not mail:
            QMessageBox.warning(w, "Erreur", "Champs vides")
            return

        if not email_regex.match(mail):
            QMessageBox.warning(w, "Erreur", "Email invalide\n\nFormat attendu: example@email.com")
            return
        
        if not user_exists(name, mail):
            CRUD.add_user(name, mail)

        USER["name"] = name
        USER["email"] = mail

        layout.removeWidget(Header)
        info.setText(f"Bienvenue, {name}!")
        page.setCurrentIndex(1)

    def open_create():
        create.show()
        info.hide()
        liste.hide()

    def close_create():
        create.hide()
        info.hide()
        it.clear(); dl.clear(); te.clear()

    def send_req():
        pattern = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
        if not pattern.match(dl.text().strip()):
            QMessageBox.warning(w, "Erreur", "\nDate invalide\n\nFormat attendu: YYYY-MM-DD")
            return

        elif datetime.strptime(dl.text().strip(), "%Y-%m-%d").date() < date.today():
            QMessageBox.warning(w, "Erreur", "\nDate invalide\n\nVeuillez entrer une date valide et non une date déjà passée...\n\n")
            return

        CRUD.add_demande(
            USER["name"],
            USER["email"],
            it.text(),
            dl.text(),
            te.toPlainText()
        )
        QMessageBox.information(w, "OK", "Demande envoyée")
        close_create()

    def show_my_reqs():
        liste.clear()
        create.hide()
        liste.show()

        buf = io.StringIO() 
        old = sys.stdout
        sys.stdout = buf
        CRUD.show_demandes()
        sys.stdout = old

        for line in buf.getvalue().split("\n"):
            # Enlever les espaces au début et à la fin
            line_clean = line.strip()

            # Ignorer les lignes vides
            if not line_clean:
                continue

            # Vérifier si le nom de l'utilisateur est dans la ligne
            if USER["name"] in line_clean:
                liste.addItem(line_clean)

    b.clicked.connect(enter)
    new.clicked.connect(open_create)
    cancel.clicked.connect(close_create)
    send.clicked.connect(send_req)
    showd.clicked.connect(show_my_reqs)

    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    client()
