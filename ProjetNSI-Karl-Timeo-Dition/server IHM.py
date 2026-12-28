import sys
import io
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
import CRUD


def server():
    app = QApplication(sys.argv)

    # ----------------- STYLE (QSS) -----------------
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
    """)

    # ----------------- MAIN WINDOW -----------------
    w = QWidget()
    w.setWindowTitle("Serveur - Gestion")
    w.setFixedSize(820, 640)

    main = QVBoxLayout(w)
    main.setContentsMargins(14, 14, 14, 14)
    main.setSpacing(12)

    header = QLabel("Gestion — demandes, projets et clients")
    header.setObjectName("Header")
    main.addWidget(header)

    # Boutons du haut
    top_row = QHBoxLayout()
    btn_dem = QPushButton("Voir toutes les demandes")
    btn_dem.setProperty("class", "secondary")
    btn_proj = QPushButton("Voir projets acceptés")
    btn_proj.setProperty("class", "secondary")
    btn_clients = QPushButton("Voir tous les clients")
    btn_clients.setProperty("class", "secondary")
    top_row.addWidget(btn_dem)
    top_row.addWidget(btn_proj)
    top_row.addWidget(btn_clients)
    top_row.addStretch()
    main.addLayout(top_row)

    # Milieu de page
    lst = QListWidget()
    lst.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    lst.setWrapping(False)

    lst2 = QListWidget()
    lst2.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    lst2.setWrapping(False)
    lst2.hide()

    details = QTextEdit()
    details.setReadOnly(True)
    details.setMinimumHeight(180)

    main.addWidget(lst, 3)
    main.addWidget(details, 2)
    main.addWidget(lst2, 2)

    # Boutons d'en bas
    h = QHBoxLayout()
    btn_acc = QPushButton("ACCEPTER")
    btn_ref = QPushButton("REFUSER")
    btn_edit = QPushButton("ÉDITER")
    btn_edit.setStyleSheet("background-color:#0055aa;")
    btn_delete_dem = QPushButton("SUPPRIMER")
    btn_delete_dem.setStyleSheet("background-color: #b30000;")

    btn_delete_client = QPushButton("SUPPRIMER")
    btn_delete_client.setStyleSheet("background-color: #b30000;")

    
    btn_delete_dem.hide()
    btn_delete_client.hide()

    h.addWidget(btn_acc)
    h.addWidget(btn_ref)
    h.addWidget(btn_edit)
    h.addStretch()
    h.addWidget(btn_delete_dem)
    h.addWidget(btn_delete_client)
    main.addLayout(h)

    # ----------------- ETAT DE LA PAGE -----------------
    current_view = {"mode": "dem"}  # "dem", "proj", "clients"
    selected = {"user": None, "email": None, "intitule": None, "deadline": None, "desc": None, "status": None}

    # ----------------- utilitaires -----------------
    def clean_tuple(text):
        t = text.strip().replace("(", "").replace(")", "")
        parts = [x.strip().strip("'").strip('"') for x in t.split(",")]
        return parts

    def make_line(username, intitule, status):
        if status == "Accepted":
            s = "✔ Accepté"
        elif status == "Not Accepted":
            s = "✖ Refusé"
        else:
            s = "⏳ En attente"
        return f"{s:<12}  {intitule}   (par {username})"

    def make_client_line(username, email):
        return f"{username}   email: {email}"

    def clear_selection():
        for k in selected.keys():
            selected[k] = None
        lst.clearSelection()
        details.clear()

    # ----------------- AFFICHAGE DES ELEMENTS -----------------
    def show_dem():
        lst2.hide()
        current_view["mode"] = "dem"
        btn_delete_dem.show()
        btn_delete_client.hide()
        btn_acc.show(); btn_ref.show(); btn_edit.show()
        details.show(); details.clear()
        lst.clear()

        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        CRUD.show_demandes()
        sys.stdout = old
        for raw in buf.getvalue().splitlines():
            if raw.strip():
                p = clean_tuple(raw)
                # p = [username, email, intitule, deadline, desc, status]
                if len(p) >= 6:
                    item_text = make_line(p[0], p[2], p[5])
                    item = QListWidgetItem(item_text)
                    item.setData(Qt.UserRole, ("dem", p))
                    lst.addItem(item)
        clear_selection()

    def show_proj():
        lst2.hide()
        current_view["mode"] = "proj"
        btn_delete_dem.show()
        btn_delete_client.hide()
        btn_acc.hide(); btn_ref.hide(); btn_edit.show()
        details.show(); details.clear()
        lst.clear()
        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        CRUD.show_projets()
        sys.stdout = old
        for raw in buf.getvalue().splitlines():
            if raw.strip():
                p = clean_tuple(raw)
                lst.addItem(make_line(p[0], p[2], "Accepted"))
        clear_selection()

    def show_clients():
        
        current_view["mode"] = "clients"
        btn_delete_dem.hide()
        btn_delete_client.show()
        btn_acc.hide(); btn_ref.hide(); btn_edit.show()
        details.hide()
        details.clear()
        lst2.clear()
        lst2.show()
        lst.clear()

        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        CRUD.show_users()
        sys.stdout = old
        for raw in buf.getvalue().splitlines():
            if raw.strip():
                p = clean_tuple(raw)  # expected [username, email]
                if len(p) >= 2:
                    item_text = make_client_line(p[0], p[1])
                    item = QListWidgetItem(item_text)
                    item.setData(Qt.UserRole, ("client", p))
                    lst.addItem(item)
        
        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        CRUD.show_demandes()
        sys.stdout = old
        username = selected["user"]
        email = selected.get("email")
        for raw in buf.getvalue().splitlines():
                if raw.strip():
                    p = clean_tuple(raw)
                    # p = [username, email, intitule, ...]
                    if len(p) >= 3 and p[0] == username:
                        item_text = make_line(p[0], p[2], p[5])
                        item = QListWidgetItem(item_text)
                        item.setData(Qt.UserRole, ("dem", p))
                        lst2.addItem(item)
        clear_selection()

    # ----------------- SELECTION -----------------
    def on_select(item: QListWidgetItem):
        if not item:
            return
        data = item.data(Qt.UserRole)
        if not data:
            return
        mode, p = data[0], data[1]
        clear_selection()
        if mode in ("dem", "proj"):
            # p = [username, email, intitule, deadline, desc, status]
            if len(p) >= 6:
                username, email, intitule, deadline, desc, status = p[0], p[1], p[2], p[3], p[4], p[5]
                selected.update(user=username, email=email, intitule=intitule, deadline=deadline, desc=desc, status=status)
                # display
                status_fr = "En attente"
                if status == "Accepted":
                    status_fr = "Accepté"
                elif status == "Not Accepted":
                    status_fr = "Refusé"
                details.show()
                details.setPlainText(
                    f"Client : {username}\n"
                    f"Email  : {email}\n\n"
                    f"Titre       : {intitule}\n"
                    f"Deadline    : {deadline}\n\n"
                    f"Description :\n{desc}\n\n"
                    f"Statut : {status_fr}"
                )
        else:  # mode clients
            if len(p) >= 2:
                username, email = p[0], p[1]
                selected.update(user=username, email=email, intitule=None, deadline=None, desc=None, status=None)
                details.hide()
                # remplir lst2 avec toutes les demandes de ce client
                lst2.clear()
                buf = io.StringIO()
                old = sys.stdout
                sys.stdout = buf
                CRUD.show_demandes()
                sys.stdout = old
                for raw in buf.getvalue().splitlines():
                    if raw.strip():
                        q = clean_tuple(raw)
                        # q = [username, email, intitule, deadline, desc, status]
                        if len(q) >= 6 and q[0] == username and q[1] == email:
                            item_text = make_line(q[0], q[2], q[5])
                            item = QListWidgetItem(item_text)
                            item.setData(Qt.UserRole, ("dem", q))
                            lst2.addItem(item)
                lst2.show()

    # ----------------- ACTIONS -----------------
    def accept():
        if not selected.get("intitule"):
            return
        CRUD.accept_projet(selected["intitule"], selected["user"], selected["email"], True)
        show_dem()

    def refuse():
        if not selected.get("intitule"):
            return
        CRUD.accept_projet(selected["intitule"], selected["user"], selected["email"], False)
        show_dem()

    def delete_dem():
        if not selected.get("intitule"):
            return
        msg = QMessageBox(w)
        msg.setWindowTitle("Attention")
        msg.setText("Êtes-vous sûr de vouloir supprimer cette demande ? Cette action est irréversible.")
        msg.setIcon(QMessageBox.Warning)
        yes = msg.addButton("Oui", QMessageBox.YesRole)
        msg.addButton("Non", QMessageBox.NoRole)
        msg.setDefaultButton(msg.button(QMessageBox.No))
        msg.exec_()
        if msg.clickedButton() == yes:
            success = CRUD.delete_demande(selected["intitule"], selected["user"])
            if not success:
                QMessageBox.warning(w, "Erreur", "Demande introuvable ou déjà supprimée.")
            clear_selection()
            show_dem()

    def delete_client():
        if not selected.get("user"):
            return
        msg = QMessageBox(w)
        msg.setWindowTitle("Attention")
        msg.setText("Supprimer ce client et toutes ses demandes ? Cette action est irréversible.")
        msg.setIcon(QMessageBox.Warning)
        yes = msg.addButton("Oui", QMessageBox.YesRole)
        msg.addButton("Non", QMessageBox.NoRole)
        msg.setDefaultButton(msg.button(QMessageBox.No))
        msg.exec_()
        if msg.clickedButton() == yes:
            username = selected["user"]
            email = selected.get("email")
            # 1) supprimer ses demandes
            buf = io.StringIO()
            old = sys.stdout
            sys.stdout = buf
            CRUD.show_demandes()
            sys.stdout = old
            for raw in buf.getvalue().splitlines():
                if raw.strip():
                    p = clean_tuple(raw)
                    # p = [username, email, intitule, ...]
                    if len(p) >= 3 and p[0] == username:
                        CRUD.delete_demande(p[2], p[0])
            # 2) supprimer le client
            success = CRUD.delete_user(username, email)
            if not success:
                QMessageBox.warning(w, "Erreur", "Client introuvable ou déjà supprimé.")
            clear_selection()
            show_clients()

    def edit_client():
        if not selected.get("user"):
            return
        dlg = QDialog(w)
        dlg.setWindowTitle("Modifier le client")
        form = QFormLayout(dlg)
        le_user = QLineEdit(selected["user"])
        le_email = QLineEdit(selected["email"] or "")
        form.addRow("Nom :", le_user)
        form.addRow("Email :", le_email)
        btn_save = QPushButton("Enregistrer")
        form.addRow(btn_save)

        def save():
            new_user = le_user.text().strip()
            new_email = le_email.text().strip()
            if not new_user or not new_email:
                QMessageBox.warning(dlg, "Erreur", "Nom et email requis.")
                return
            # Appel CRUD
            CRUD.modify_user(selected["user"], selected["email"], new_user, new_email)
            dlg.accept()
            show_clients()

        btn_save.clicked.connect(save)
        dlg.exec_()

    def edit_demande():
        if not selected.get("intitule"):
            return
        # build dialog
        dlg = QDialog(w)
        dlg.setWindowTitle("Modifier la demande")
        form = QFormLayout(dlg)
        title = QLineEdit(selected["intitule"])
        deadline = QLineEdit(selected.get("deadline") or "")
        desc = QTextEdit(selected.get("desc") or "")
        status = QComboBox()
        # map current status to display

        form.addRow("Titre :", title)
        form.addRow("Deadline :", deadline)
        form.addRow("Description :", desc)

        btn_save = QPushButton("Enregistrer")
        form.addRow(btn_save)

        def save():
            new_title = title.text().strip()
            new_deadline = deadline.text().strip()
            new_desc = desc.toPlainText().strip()
            CRUD.modify_demande(selected["intitule"], selected["user"], new_title, new_deadline, new_desc)
            dlg.accept()
            show_dem()

        btn_save.clicked.connect(save)
        dlg.exec_()


    # ----------------- CONNECTS -----------------
    btn_dem.clicked.connect(show_dem)
    btn_proj.clicked.connect(show_proj)
    btn_clients.clicked.connect(show_clients)
    lst.itemClicked.connect(on_select)
    btn_acc.clicked.connect(accept)
    btn_ref.clicked.connect(refuse)
    btn_delete_dem.clicked.connect(delete_dem)
    btn_delete_client.clicked.connect(delete_client)
    btn_edit.clicked.connect(lambda: edit_client() if current_view["mode"] == "clients" else edit_demande())

    # start with demandes
    show_dem()

    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    server()
