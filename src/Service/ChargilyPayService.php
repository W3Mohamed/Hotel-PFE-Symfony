<?php

namespace App\Service;

use Symfony\Contracts\HttpClient\HttpClientInterface;
use Symfony\Component\DependencyInjection\ParameterBag\ParameterBagInterface;

class ChargilyPayService
{
    private $httpClient;
    private $secretKey;
    private $publicKey;
    private $baseUrl = 'https://pay.chargily.com/test/api/v2';

    public function __construct(HttpClientInterface $httpClient, ParameterBagInterface $params)
    {
        $this->httpClient = $httpClient;
        $this->secretKey = $params->get('chargily_secret_key');
        $this->publicKey = $params->get('chargily_public_key');
    }

    public function createCheckout(array $data): array
    {
        try {
            $response = $this->httpClient->request('POST', $this->baseUrl . '/checkouts', [
                'headers' => [
                    'Authorization' => 'Bearer ' . $this->secretKey,
                    'Content-Type' => 'application/json',
                ],
                'json' => $data
            ]);
    
            return $response->toArray();
    
        } catch (\Symfony\Contracts\HttpClient\Exception\ClientExceptionInterface $e) {
            $response = $e->getResponse();
            $errorDetails = $response->getContent(false); // Récupère le corps de la réponse d'erreur
            throw new \Exception("Erreur Chargily: " . $errorDetails);
        }
    }
    public function getCheckout(string $checkoutId): array
    {
        $response = $this->httpClient->request('GET', $this->baseUrl . '/checkouts/' . $checkoutId, [
            'headers' => [
                'Authorization' => 'Bearer ' . $this->secretKey,
            ]
        ]);

        return $response->toArray();
    }

    public function verifyWebhook(string $signature, string $payload): bool
    {
        $expectedSignature = hash_hmac('sha256', $payload, $this->secretKey);
        return hash_equals($signature, $expectedSignature);
    }
}