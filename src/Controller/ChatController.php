<?php

namespace App\Controller;

use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
use Symfony\Component\HttpFoundation\JsonResponse;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\Routing\Attribute\Route;
use Symfony\Contracts\HttpClient\HttpClientInterface;

class ChatController extends AbstractController
{
    private const RAG_URL = 'http://127.0.0.1:8001/chat';

    public function __construct(
        private HttpClientInterface $httpClient,
    ) {}

    #[Route('/api/chat', name: 'api_chat', methods: ['POST'])]
    public function chat(Request $request): JsonResponse
    {
        $data = json_decode($request->getContent(), true);
        $question = $data['question'] ?? null;

        if (!$question || !is_string($question) || trim($question) === '') {
            return new JsonResponse(['error' => 'Question manquante'], 400);
        }

        try {
            $response = $this->httpClient->request('POST', self::RAG_URL, [
                'json' => ['question' => $question],
                'timeout' => 30,
            ]);

            return new JsonResponse($response->toArray());
        } catch (\Throwable $e) {
            return new JsonResponse([
                'error' => 'Service RAG indisponible',
                'details' => $e->getMessage(),
            ], 503);
        }
    }
}