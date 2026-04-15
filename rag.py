import random

class QuizRAG:
    def __init__(self, embedding_index, llm_fn):
        self.index = embedding_index
        self.llm = llm_fn
        self.data = embedding_index.data
    
    def generar_pregunta(self):
        correcta = random.choice(self.data)
        
        definicion = correcta["definicion"]
        
        # 🔥 1. similares (difícil)
        similares = self.index.buscar_similares(definicion, k=10)
        
        distractores_similares = [
            item["palabra"]
            for item in similares
            if item["palabra"] != correcta["palabra"]
        ]
        
        # 🔥 2. aleatorios (fácil / control)
        aleatorios = [
            item["palabra"]
            for item in self.data
            if item["palabra"] != correcta["palabra"]
        ]
        
        random.shuffle(aleatorios)
        
        # 🔥 mezcla inteligente
        distractores = []
        
        # 1 similar + 2 random → balance perfecto
        if distractores_similares:
            distractores.append(distractores_similares[0])
        
        distractores += aleatorios[:2]
        
        opciones = [correcta["palabra"]] + distractores
        random.shuffle(opciones)
        
        return {
            "definicion": definicion,
            "opciones": opciones,
            "respuesta": correcta["palabra"]
        }
    
    def generar_feedback(self, correcto, palabra):
        # 🔥 80% local (rápido y gratis)
        if random.random() < 0.8:
            if correcto:
                return random.choice([
                    "😄 ¡Bien ahí pues!",
                    "🔥 ¡Ese sí sabe!",
                    "👏 ¡Correcto, mi llave!",
                    "💯 ¡De una!"
                ])
            else:
                return f"😅 Era {palabra}, pilas pues"
        
        # 🔥 20% LLM (variedad)
        try:
            if correcto:
                prompt = f"Responde como pastuso, corto y gracioso felicitando por acertar '{palabra}'"
            else:
                prompt = f"Responde como pastuso, gracioso burlándote por fallar '{palabra}'"
            
            return self.llm(prompt)
        
        except:
            return "😄 ¡Bien!" if correcto else f"😅 Era {palabra}"