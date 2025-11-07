# Boop Game - Agente Alpha-Beta con Reinforcement Learning

Este proyecto implementa el juego de mesa **Boop** en C++ con un agente de IA basado en poda alpha-beta y tabla de transposición. Además, incluye una implementación completa de **Reinforcement Learning** usando Gymnasium para comparar y validar los valores heurísticos del agente alpha-beta.

## 📋 Descripción del Proyecto

**Boop** es un juego de estrategia donde los jugadores colocan gatitos y gatos en un tablero 6x6. Las piezas "boopean" (empujan) a las adyacentes, y el objetivo es formar una línea de 3 gatos adultos.

### Componentes Principales

1. **Motor del Juego (C++)**: Implementación completa del juego Boop
2. **Agente Alpha-Beta (C++)**: IA con poda alpha-beta, tabla de transposición y función heurística
3. **Agente RL (Python)**: Agente de aprendizaje profundo usando Gymnasium y Stable-Baselines3
4. **Sistema de Evaluación**: Herramientas para comparar ambos agentes

## 🚀 Inicio Rápido

### Prerrequisitos

- **C++17** o superior
- **Python 3.8+**
- **make**
- **g++**

### Compilar el Proyecto

```bash
# Compilar todo (juego principal, demo del agente, y librería compartida)
make clean
make

# Solo compilar la librería para Python
make libboop
```

### Instalar Dependencias de Python

```bash
pip install -r requirements.txt
```

Las dependencias incluyen:
- `gymnasium` - Framework de RL estándar
- `stable-baselines3` - Implementaciones de DQN y PPO
- `torch` - Backend de deep learning
- `numpy` - Operaciones numéricas

## 🎮 Uso del Juego en C++

### Jugar Contra la IA Alpha-Beta

```bash
./bin/boop_game
```

El juego te preguntará si quieres jugar contra la IA y la profundidad de búsqueda.

**Formato de entrada:**
```
Tu movimiento: 2,3,g    # Fila 2, columna 3, gatito
Tu movimiento: 4,1,G    # Fila 4, columna 1, gato adulto
```

### Demo del Agente Alpha-Beta

```bash
./bin/agent_demo
```

Este programa:
1. Genera un tablero aleatorio
2. Muestra los mejores movimientos según la heurística simple
3. Ejecuta minimax con alpha-beta y muestra el mejor movimiento
4. Imprime estadísticas (nodos explorados, tiempo, score)

## 🤖 Reinforcement Learning con Gymnasium

La carpeta `python_rl/` contiene una implementación completa de RL para:
1. Entrenar agentes que aprendan a jugar Boop
2. Comparar decisiones del agente RL con el agente alpha-beta
3. **Validar si los valores heurísticos del alpha-beta son óptimos**

### Paso 1: Entrenar un Agente

```bash
cd python_rl

# Entrenar con DQN (recomendado para principiantes)
python train.py --algorithm dqn --timesteps 100000 --n-envs 4

# Entrenar con PPO (más estable pero más lento)
python train.py --algorithm ppo --timesteps 200000 --n-envs 8
```

**Parámetros importantes:**
- `--algorithm`: `dqn` o `ppo`
- `--timesteps`: Número total de pasos de entrenamiento
- `--n-envs`: Entornos paralelos (más = más rápido)
- `--no-opponent`: Entrenar sin oponente (auto-juego)
- `--no-alpha-beta-reward`: No usar scores del alpha-beta

Los modelos se guardan en:
- `models/best_dqn/` - Mejor modelo durante entrenamiento
- `models/checkpoints/` - Checkpoints periódicos
- `models/dqn_final.zip` - Modelo final

### Paso 2: Evaluar el Agente Entrenado

```bash
# Evaluar rendimiento
python evaluate.py models/dqn_final.zip --algorithm dqn --n-games 20 --render

# Comparar decisiones con alpha-beta
python evaluate.py models/dqn_final.zip --algorithm dqn --compare
```

El modo `--compare` muestra:
- Decisión del agente RL
- Decisión del agente alpha-beta
- **Score alpha-beta para ambas jugadas**
- **Eficiencia de la jugada del RL** = (score_rl / score_alpha_beta) × 100%

Esto permite determinar si los valores heurísticos del alpha-beta son ideales.

### Paso 3: Jugar Interactivamente

```bash
# Humano vs Alpha-Beta
python play_console.py --player1 human --player2 alphabeta

# Humano vs RL
python play_console.py --player1 human --player2 rl --model2 models/dqn_final.zip

# RL vs Alpha-Beta (comparación directa)
python play_console.py --player1 rl --player2 alphabeta --model1 models/dqn_final.zip

# RL vs RL (dos modelos diferentes)
python play_console.py --player1 rl --player2 rl \
    --model1 models/dqn_final.zip --model2 models/ppo_final.zip
```

Durante el juego, se muestran los **scores alpha-beta** para cada jugada del agente RL, permitiendo evaluar su eficiencia en tiempo real.

## 📊 Análisis de Eficiencia: Validación de Valores Alpha-Beta

### Metodología

El sistema utiliza los scores del agente alpha-beta para entrenar y evaluar el agente RL:

1. **Durante el Entrenamiento:**
   - Cada jugada del agente RL obtiene un score del evaluador heurístico alpha-beta
   - Este score se usa como parte de la función de recompensa
   - El agente aprende a maximizar estos scores

2. **Durante la Evaluación:**
   - Se comparan las decisiones del agente RL con las del alpha-beta
   - Se calcula la eficiencia: `(score_rl / score_optimal) × 100%`
   - Si el RL encuentra jugadas con scores similares o mejores consistentemente, sugiere que:
     - Los valores heurísticos son razonables
     - Existen posiblemente múltiples estrategias válidas
     - El espacio de búsqueda tiene buenas soluciones alternativas

### Ejemplo de Análisis

```bash
# 1. Entrenar el agente RL
python train.py --algorithm dqn --timesteps 200000

# 2. Comparar múltiples veces
for i in {1..10}; do
    python evaluate.py models/dqn_final.zip --compare >> comparison_results.txt
done

# 3. Analizar resultados
# Si la eficiencia promedio es > 80%, los valores son buenos
# Si es > 95%, los valores son muy buenos
# Si el RL encuentra consistentemente scores mejores, revisar heurística
```

## 🏗️ Arquitectura del Sistema

### Componentes C++

```
include/
├── BoopGame.h         # Clases del juego (Board, Piece, Player, Boop)
├── Agent.h            # Agente alpha-beta con tabla de transposición
└── BoopWrapper.h      # Interfaz C para Python (extern "C")

src/
├── BoopGame.cpp       # Implementación del juego (singleton, placePiece, etc.)
├── BoopGameMain.cpp   # main() para el juego interactivo
├── Agent.cpp          # Minimax, alpha-beta, heurística
└── BoopWrapper.cpp    # Wrapper C para Python (ctypes)
```

### Componentes Python

```
python_rl/
├── boop_wrapper.py    # Interfaz ctypes con la librería C++
├── boop_env.py        # Entorno Gymnasium
├── train.py           # Script de entrenamiento (DQN/PPO)
├── evaluate.py        # Evaluación y comparación
├── play_console.py    # Interfaz de juego interactivo
└── README.md          # Documentación detallada
```

### Flujo de Datos

```
C++ Game Engine (libboop.so)
    ↕ ctypes
Python Wrapper (boop_wrapper.py)
    ↕
Gymnasium Environment (boop_env.py)
    ↕
RL Algorithms (DQN/PPO)
    ↕
Trained Model (.zip)
    ↕
Evaluation & Comparison
```

## 🎯 Características Avanzadas

### Agente Alpha-Beta

- **Minimax con poda alpha-beta**: Búsqueda eficiente del árbol de juego
- **Tabla de transposición**: Caché de estados visitados para evitar recálculos
- **Función heurística sofisticada**:
  - Control del centro del tablero
  - Valor de piezas (gatos > gatitos)
  - Detección de amenazas (alineaciones de 2)
  - Evaluación de recursos disponibles
  - Boops beneficiosos vs perjudiciales

### Agente RL

- **Arquitectura flexible**: Soporta DQN y PPO
- **Recompensa shaped**: Usa scores alpha-beta + resultado del juego
- **Entrenamiento paralelo**: Múltiples entornos simultáneos
- **Callbacks avanzados**: Evaluación periódica, checkpoints
- **Observación rica**: Estado del tablero + recursos de ambos jugadores

## 📈 Monitoreo del Entrenamiento

Visualiza el progreso del entrenamiento con TensorBoard:

```bash
tensorboard --logdir python_rl/logs
```

Luego abre http://localhost:6006 en tu navegador.

**Métricas clave:**
- `rollout/ep_rew_mean` - Recompensa promedio por episodio
- `train/loss` - Pérdida del modelo
- `eval/mean_reward` - Recompensa en evaluación
- `eval/mean_ep_length` - Duración promedio de episodios

## 🔧 Personalización

### Ajustar la Heurística del Alpha-Beta

Edita las constantes en `include/Agent.h`:

```cpp
const int REWARD_BOOP_OPPONENT_OUT_OF_BOUNDS = 2;
const int REWARD_BOOP_ME_OUT_OF_BOUNDS = -1;
const int REWARD_BOOP_NORMAL = 1;
const int REWARD_BOOP_OPPONENT_TO_ALIGNMENT = -8;
const int REWARD_BOOP_ME_TO_ALIGNMENT = 5;
```

### Ajustar la Recompensa del RL

Edita `_calculate_reward()` en `python_rl/boop_env.py`:

```python
def _calculate_reward(self, alpha_beta_score: int) -> float:
    reward = alpha_beta_score / 10.0  # Ajusta el normalizador
    
    if self.game.is_game_over():
        winner = self.game.get_winner()
        if winner == 1:
            reward += 100.0  # Ajusta recompensa de victoria
        elif winner == 2:
            reward -= 100.0  # Ajusta penalización de derrota
    
    return reward
```

## 📝 Ejemplos Completos

### Pipeline Completo: Entrenamiento → Evaluación → Juego

```bash
# 1. Compilar
make clean && make

# 2. Entrenar agente RL
cd python_rl
python train.py --algorithm dqn --timesteps 150000 --n-envs 4

# 3. Evaluar rendimiento
python evaluate.py models/dqn_final.zip --n-games 30 --render

# 4. Comparar con alpha-beta (análisis de eficiencia)
python evaluate.py models/dqn_final.zip --compare

# 5. Jugar como humano contra el RL
python play_console.py --player1 human --player2 rl --model2 models/dqn_final.zip
```

### Comparar DQN vs PPO

```bash
# Entrenar ambos
python train.py --algorithm dqn --timesteps 100000 --save-path models_dqn
python train.py --algorithm ppo --timesteps 100000 --save-path models_ppo

# Evaluar ambos
python evaluate.py models_dqn/dqn_final.zip --algorithm dqn --n-games 20
python evaluate.py models_ppo/ppo_final.zip --algorithm ppo --n-games 20

# Enfrentarlos directamente
python play_console.py --player1 rl --player2 rl \
    --model1 models_dqn/dqn_final.zip --model2 models_ppo/ppo_final.zip
```

## 🐛 Solución de Problemas

### Error: "libboop.so not found"

```bash
cd .. && make clean && make libboop
```

### El agente RL no aprende bien

- Aumenta `--timesteps` (prueba 500000+)
- Ajusta `--learning-rate` (entre 1e-5 y 1e-3)
- Usa más entornos: `--n-envs 8`
- Prueba PPO si DQN no funciona
- Revisa la función de recompensa

### El agente alpha-beta siempre gana

- Es normal al principio, el alpha-beta es fuerte
- Entrena por más tiempo (200k+ timesteps)
- Verifica que `use_alpha_beta_reward=True` para aprendizaje guiado

## 📚 Documentación Adicional

- **[Python RL README](python_rl/README.md)** - Documentación detallada del sistema RL
- **Código comentado** - Todos los archivos incluyen comentarios explicativos
- **Ejemplos en README** - Múltiples casos de uso documentados

## 🎓 Conclusiones

Este sistema permite:

✅ **Entrenar agentes de RL** para jugar Boop  
✅ **Usar scores del agente alpha-beta** para guiar el aprendizaje  
✅ **Comparar decisiones** entre RL y alpha-beta  
✅ **Validar la calidad** de los valores heurísticos del alpha-beta  
✅ **Jugar interactivamente** con diferentes configuraciones  

### Validación de Valores Alpha-Beta

Para determinar si los valores heurísticos son ideales:

1. **Velocidad de convergencia**: Un buen conjunto de valores permite al RL converger más rápido
2. **Eficiencia de jugadas**: Si el RL consistentemente encuentra jugadas con scores similares (>90%), los valores son buenos
3. **Correlación resultados-scores**: Si partidas con scores altos correlacionan con victorias, los valores son predictivos
4. **Diversidad de estrategias**: Si el RL encuentra múltiples estrategias válidas, sugiere un espacio de búsqueda rico

## 📜 Licencia

Este proyecto es de código abierto y está disponible bajo los términos especificados en el repositorio.

## 👥 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el repositorio
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 🔗 Referencias

- **Gymnasium**: https://gymnasium.farama.org/
- **Stable-Baselines3**: https://stable-baselines3.readthedocs.io/
- **Alpha-Beta Pruning**: https://en.wikipedia.org/wiki/Alpha%E2%80%93beta_pruning
- **Boop Board Game**: https://boardgamegeek.com/boardgame/355483/boop
