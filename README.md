# 🏨 Système de Gestion Hôtelière

### 🎓 Projet de Fin d'Études (Licence en Systèmes d'Information)

Une application web complète conçue pour digitaliser les opérations hôtelières, allant de la réservation multi-chambres pour les clients à la gestion administrative automatisée. Ce projet met l'accent sur une logique métier robuste et une expérience utilisateur fluide.

---

## 🚀 Fonctionnalités Clés

### 👤 Interface Client
* **Réservation Multi-Chambres :** Possibilité de réserver plusieurs chambres de types différents dans une seule et même commande.
* **Services Additionnels :** Intégration de services (spa, petit-déjeuner, transport) directement liés à la réservation.
* **Système d'Emailing Automatisé :** * Confirmation instantanée de réservation par mail.
    * Génération de liens sécurisés pour l'annulation directe via la boîte de réception.
* **Disponibilité Dynamique :** Vérification en temps réel des chambres et calcul automatique des tarifs.
* **Gestion des Contacts :** ChatBot intégré pour les demandes de renseignements.

### 🛠 Tableau de Bord Administrateur (Back-Office)
* **Propulsé par EasyAdmin :** Interface professionnelle permettant de piloter tout l'écosystème de l'hôtel.
* **Gestion des Réservations :** Suivi, validation ou modification des dossiers clients.
* **Inventaire des Chambres & Services :** Gestion complète (CRUD) des types de chambres, des prix et des prestations.
* **Relation Client :** Centralisation des messages de contact et des demandes spécifiques.

---

## 💻 Stack Technique

* **Backend :** Symfony (PHP)
* **Panel Admin :** EasyAdmin Bundle
* **Frontend :** JavaScript (Vanilla), Tailwind CSS, HTML5
* **Base de données :** MySQL
* **Mailing :** Système basé sur PHP (PHPMailer / Symfony Mailer)

---

## ⚙️ Configuration locale

Le fichier `.env` fournit les valeurs locales utilisées par Symfony. Il est ignoré par Git :

* `DATABASE_URL` : connexion MySQL. Créez une base `hotel` dans phpMyAdmin et adaptez les identifiants et la version MySQL à votre installation WAMP.
* `APP_SECRET` : secret local Symfony, déjà généré dans le `.env`.
* `MAILER_DSN` : serveur SMTP local sur le port `1025` (Mailpit/MailHog). Configurez un SMTP réel si vous voulez envoyer des e-mails hors développement.
* `SITE_URL` : URL publique du site, à adapter si l'adresse locale diffère.
* `CHARGILY_SECRET_KEY` et `CHARGILY_PUBLIC_KEY` : clés de test du compte Chargily, nécessaires pour les paiements.
* `MESSENGER_TRANSPORT_DSN` : transport des e-mails/messages via Doctrine et MySQL.

À noter : `compose.yaml` démarre actuellement PostgreSQL, alors que les migrations du projet ciblent MySQL. La configuration `.env` est donc préparée pour MySQL/WAMP.

---

## 🧩 Points Forts Techniques

* **Architecture Relationnelle :** Schéma MySQL optimisé pour gérer les relations complexes (Many-to-Many) entre Réservations, Chambres et Services.
* **Sécurité :** Mise en place de tokens uniques et sécurisés pour les processus d'annulation par email.
* **Design Moderne :** Interface responsive conçue avec Tailwind CSS pour une accessibilité mobile optimale.
