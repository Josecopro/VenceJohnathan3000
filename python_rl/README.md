# Boop Game - Reinforcement Learning Agent

Este directorio contiene la implementación de un agente de aprendizaje profundo (Deep Learning) usando Gymnasium para jugar al juego Boop y comparar su rendimiento con el agente de poda alpha-beta ya implementado.

## Descripción General

El proyecto permite:
1. **Entrenar** un agente de RL (DQN o PPO) para jugar Boop
2. **Evaluar** el rendimiento del agente entrenado
3. **Comparar** las decisiones del agente RL con las del agente alpha-beta
4. **Jugar** interactivamente con diferentes tipos de agentes

El sistema utiliza los **scores del agente alpha-beta** como parte de la función de recompensa para guiar el entrenamiento del agente RL, permitiendo validar si los valores de poda alpha-beta son ideales.

## Requisitos Previos

### 1. Compilar la Librería C++

Primero, compila la librería compartida que permite a Python interactuar con el motor del juego:

```bash
cd /home/runner/work/VenceJohnathan3000/VenceJohnathan3000
make clean
make libboop
```

Esto generará `lib/libboop.so`.

### 2. Instalar Dependencias de Python

```bash
pip install -r requirements.txt
```

Las dependencias incluyen:
- `gymnasium` - Framework de RL
- `stable-baselines3` - Algoritmos de RL (DQN, PPO)
- `torch` - Backend de PyTorch
- `numpy` - Operaciones numéricas
- `matplotlib` - Visualización (opcional)

## Paso a Paso: Del Entrenamiento al Juego

### Paso 1: Entrenar el Agente RL

Entrena un agente usando el algoritmo DQN contra el agente alpha-beta:

```bash
cd python_rl
python train.py --algorithm dqn --timesteps 100000 --n-envs 4
```

**Opciones disponibles:**
- `--algorithm`: Algoritmo a usar (`dqn` o `ppo`)
- `--timesteps`: Número total de pasos de entrenamiento
- `--learning-rate`: Tasa de aprendizaje (default: 1e-4)
- `--n-envs`: Número de entornos paralelos para entrenamiento
- `--no-opponent`: Entrenar sin oponente (auto-juego)
- `--no-alpha-beta-reward`: No usar scores alpha-beta en la recompensa
- `--save-path`: Directorio para guardar modelos (default: `models`)
- `--log-path`: Directorio para logs de TensorBoard (default: `logs`)

**Ejemplo con más pasos:**
```bash
python train.py --algorithm ppo --timesteps 500000 --n-envs 8 --learning-rate 3e-4
```

Los modelos se guardarán en:
- `models/best_dqn/` - Mejor modelo durante entrenamiento
- `models/checkpoints/` - Checkpoints periódicos
- `models/dqn_final.zip` - Modelo final

### Paso 2: Evaluar el Agente Entrenado

Evalúa el rendimiento del agente entrenado contra el agente alpha-beta:

```bash
python evaluate.py models/dqn_final.zip --algorithm dqn --n-games 20 --render
```

**Opciones disponibles:**
- `model_path`: Ruta al modelo entrenado (`.zip`)
- `--algorithm`: Algoritmo usado (`dqn` o `ppo`)
- `--n-games`: Número de juegos a evaluar
- `--no-opponent`: Evaluar sin oponente
- `--render`: Mostrar cada juego en consola
- `--compare`: Comparar decisiones del RL con alpha-beta

**Ejemplo de comparación directa:**
```bash
python evaluate.py models/best_dqn/best_model.zip --algorithm dqn --compare
```

Esto mostrará:
- La decisión del agente RL
- La decisión del agente alpha-beta
- El score alpha-beta para ambas jugadas
- La eficiencia de la jugada del RL comparada con alpha-beta

### Paso 3: Jugar Interactivamente

Juega partidas interactivas con diferentes configuraciones:

#### Humano vs Alpha-Beta
```bash
python play_console.py --player1 human --player2 alphabeta
```

#### Humano vs RL
```bash
python play_console.py --player1 human --player2 rl --model2 models/dqn_final.zip
```

#### RL vs Alpha-Beta
```bash
python play_console.py --player1 rl --player2 alphabeta --model1 models/dqn_final.zip
```

#### RL vs RL
```bash
python play_console.py --player1 rl --player2 rl \
    --model1 models/dqn_final.zip --model2 models/ppo_final.zip
```

**Formato de entrada para humanos:**
```
Tu movimiento: 2,3,g    # Fila 2, columna 3, gatito
Tu movimiento: 4,1,G    # Fila 4, columna 1, gato adulto
```

## Arquitectura del Sistema

### Componentes Principales

1. **`boop_wrapper.py`**: Interfaz ctypes para comunicarse con la librería C++
   - `BoopGame`: Wrapper del juego
   - `BoopAgent`: Wrapper del agente alpha-beta

2. **`boop_env.py`**: Entorno Gymnasium
   - Implementa la API estándar de Gymnasium
   - Espacio de observación: Estado del tablero (6x6) + recursos de jugadores
   - Espacio de acciones: 72 acciones posibles (6x6 posiciones × 2 tipos de pieza)
   - Función de recompensa que incluye scores del agente alpha-beta

3. **`train.py`**: Script de entrenamiento
   - Soporta DQN y PPO
   - Entrenamiento paralelo con múltiples entornos
   - Callbacks para evaluación y checkpoints

4. **`evaluate.py`**: Script de evaluación
   - Evalúa rendimiento del agente entrenado
   - Compara decisiones con alpha-beta
   - Calcula estadísticas de victoria

5. **`play_console.py`**: Interfaz de juego interactivo
   - Soporta humano, alpha-beta y RL
   - Muestra scores alpha-beta para cada jugada del RL

## Uso de Scores Alpha-Beta para Entrenamiento

El sistema utiliza la función de evaluación del agente alpha-beta para calcular recompensas:

```python
# En cada jugada del agente RL:
1. Se obtiene el score heurístico de la jugada usando evaluatePosition()
2. Este score se normaliza y se usa como parte de la recompensa
3. Se agregan recompensas adicionales por victoria/derrota
4. El agente aprende a maximizar estas recompensas
```

**Ventajas:**
- El agente RL aprende de la experiencia del agente alpha-beta
- Permite validar si los valores heurísticos del alpha-beta son óptimos
- Acelera el entrenamiento al proporcionar señales más informativas

## Análisis de Eficiencia

Para verificar si los valores de poda alpha-beta son ideales:

1. **Entrenar el agente RL:**
```bash
python train.py --algorithm dqn --timesteps 200000
```

2. **Comparar decisiones:**
```bash
python evaluate.py models/dqn_final.zip --compare
```

El script mostrará:
- **Score alpha-beta** para la jugada del RL
- **Score alpha-beta** para la jugada óptima según alpha-beta
- **Eficiencia** = (score_rl / score_alpha_beta) × 100%

Si el agente RL consistentemente encuentra jugadas con scores similares o mejores, sugiere que:
- Los valores heurísticos del alpha-beta son razonables
- Existen posiblemente otras estrategias válidas
- El espacio de búsqueda tiene múltiples soluciones buenas

## Monitoreo del Entrenamiento

Puedes monitorear el entrenamiento con TensorBoard:

```bash
tensorboard --logdir logs
```

Luego abre http://localhost:6006 en tu navegador.

Métricas importantes:
- `rollout/ep_rew_mean`: Recompensa media por episodio
- `train/loss`: Pérdida del modelo
- `eval/mean_reward`: Recompensa media en evaluación

## Estructura de Archivos

```
python_rl/
├── boop_wrapper.py      # Interfaz Python-C++
├── boop_env.py          # Entorno Gymnasium
├── train.py             # Script de entrenamiento
├── evaluate.py          # Script de evaluación
├── play_console.py      # Interfaz de juego
├── models/              # Modelos entrenados (generado)
│   ├── best_dqn/
│   ├── checkpoints/
│   └── dqn_final.zip
└── logs/                # Logs de TensorBoard (generado)
```

## Ejemplos Completos

### Ejemplo 1: Pipeline Completo de Entrenamiento

```bash
# 1. Compilar librería
cd ..
make clean && make libboop

# 2. Entrenar agente
cd python_rl
python train.py --algorithm dqn --timesteps 150000 --n-envs 4

# 3. Evaluar
python evaluate.py models/dqn_final.zip --n-games 30 --render

# 4. Comparar con alpha-beta
python evaluate.py models/dqn_final.zip --compare

# 5. Jugar
python play_console.py --player1 human --player2 rl --model2 models/dqn_final.zip
```

### Ejemplo 2: Comparar DQN vs PPO

```bash
# Entrenar ambos
python train.py --algorithm dqn --timesteps 100000 --save-path models_dqn
python train.py --algorithm ppo --timesteps 100000 --save-path models_ppo

# Evaluar ambos
python evaluate.py models_dqn/dqn_final.zip --algorithm dqn --n-games 20
python evaluate.py models_ppo/ppo_final.zip --algorithm ppo --n-games 20

# Enfrentarlos
python play_console.py --player1 rl --player2 rl \
    --model1 models_dqn/dqn_final.zip --model2 models_ppo/ppo_final.zip
```

## Troubleshooting

### Error: "libboop.so not found"
```bash
cd .. && make clean && make libboop
```

### Error: "CUDA not available"
Si no tienes GPU, stable-baselines3 usará CPU automáticamente. Para forzar CPU:
```python
import torch
torch.set_num_threads(4)  # Ajustar según tus CPU cores
```

### El agente no aprende bien
- Aumenta `--timesteps` (prueba 500000+)
- Ajusta `--learning-rate` (prueba valores entre 1e-5 y 1e-3)
- Usa `--n-envs` mayor para más experiencia en paralelo
- Prueba el algoritmo PPO si DQN no funciona bien

### Evaluación muestra muchas derrotas
- El agente alpha-beta es fuerte, es normal que gane al principio
- Entrena por más tiempo
- Considera ajustar la función de recompensa en `boop_env.py`

## Conclusiones

Este sistema permite:
✅ Entrenar agentes de RL para jugar Boop
✅ Usar scores del agente alpha-beta para guiar el aprendizaje
✅ Comparar decisiones entre RL y alpha-beta
✅ Validar la calidad de los valores heurísticos del alpha-beta
✅ Jugar interactivamente con diferentes configuraciones

El uso de los scores alpha-beta como parte de la recompensa permite determinar si esos valores son ideales observando:
1. La velocidad de convergencia del entrenamiento
2. La eficiencia de las jugadas del agente RL
3. La correlación entre scores alpha-beta y resultados de partida
