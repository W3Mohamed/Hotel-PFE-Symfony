---
title: "Politique d'annulation"
type: policy
language: fr
sources:
  - src/Controller/HotelController.php
  - templates/annulation.html.twig
  - templates/emails/reservation_confirmation.html.twig
  - templates/emails/reservation_annulation.html.twig
  - hotel.sql
confidence: "Conditions communiquées aux clients"
reviewed: "2026-12-31"
---

# Politique d'annulation

## Conditions

- L'annulation est gratuite jusqu'à **trois jours avant la date d'arrivée**.
- Pour une annulation effectuée moins de trois jours avant l'arrivée, des frais équivalents à **une nuitée** sont retenus.
- Le montant des frais est calculé sur la base du tarif du séjour.

## Comment le client déclenche l'annulation

1. Ouvrez le lien d'annulation inclus dans votre e-mail de confirmation.
2. Vérifiez les informations du séjour.
3. Confirmez l'annulation sur la page.

Une confirmation de l'annulation est envoyée par e-mail. Si vous avez besoin d'aide, contactez directement l'hôtel.