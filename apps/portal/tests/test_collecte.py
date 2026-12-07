from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.clients.models import Client
from apps.clients.services import issue_portal_token
from apps.orders.models import Commande
from apps.tenants.models import Pressing


class PortalCollecteTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.pressing = Pressing.objects.create(name="Pressing A")
        self.client_portal = Client.objects.create(
            name="Awa",
            phone_number="70123456",
            pressing=self.pressing,
        )
        self.portal_token = issue_portal_token(self.client_portal)

    def test_client_can_submit_collection_request(self):
        response = self.api.post(
            reverse("portal:collectes"),
            {
                "collect_address": "Secteur 15, Ouaga",
                "creneau": "Demain matin",
                "notes": "Appeler à l'arrivée",
                "articles": [{"clothing_type": "Chemise", "quantity": 2}],
            },
            format="json",
            HTTP_X_PORTAL_TOKEN=self.portal_token,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        commande = Commande.objects.get(pk=response.data["id"])
        self.assertEqual(commande.client, self.client_portal)
        self.assertEqual(commande.pressing, self.pressing)
        self.assertEqual(commande.canal, Commande.Canal.EN_LIGNE)
        self.assertEqual(commande.delivery_status, Commande.DeliveryStatus.A_COLLECTER)
        self.assertEqual(
            commande.collect_address,
            "Secteur 15, Ouaga — Créneau : Demain matin — Note : Appeler à l'arrivée",
        )
        self.assertEqual(commande.total_price, Decimal("1000.00"))
