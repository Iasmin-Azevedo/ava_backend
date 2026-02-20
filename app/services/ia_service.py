class IAService:
    def gerar_feedback(self, acertos: int, total: int) -> str:
        """
        Gera um feedback baseado em heurísticas (regras simples).
        Padrão Strategy: No futuro irei plugar uma IA real aqui 
        sem precisar alterar as rotas ou os outros serviços.
        """
        # Proteção interna do serviço contra divisão por zero
        if total <= 0:
            return "Avaliação sem questões processadas."

        percentual = (acertos / total) * 100
        
        if percentual == 100:
            return "Parabéns! Você dominou esse conteúdo completamente. 🌟"
        elif percentual >= 70:
            return "Muito bom! Você entendeu a maior parte, mas revise os erros. 👍"
        else:
            return "Parece que você teve dificuldades. Que tal revisarmos o material base? 📚"