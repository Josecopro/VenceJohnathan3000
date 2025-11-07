# Tutorial Completo: Validación de Valores Alpha-Beta con Deep Learning

## Objetivo

Este tutorial te guía paso a paso en cómo usar **Deep Learning** con **Gymnasium** para validar si los valores de la poda alpha-beta del agente ya implementado son ideales.

## 🎯 ¿Qué vamos a lograr?

1. Entrenar un agente de RL que aprenda a jugar Boop
2. Usar los **scores del agente alpha-beta** como señal de recompensa
3. Comparar las decisiones de ambos agentes
4. Determinar si los valores heurísticos del alpha-beta son óptimos
5. Jugar partidas entre ambos agentes en la interfaz de consola

## 📚 Conceptos Clave

### ¿Por qué usar RL para validar alpha-beta?

El agente de **poda alpha-beta** usa valores heurísticos fijos para evaluar posiciones:
- `REWARD_BOOP_OPPONENT_OUT_OF_BOUNDS = 2`
- `REWARD_BOOP_ME_OUT_OF_BOUNDS = -1`
- `REWARD_BOOP_NORMAL = 1`
- etc.

Un agente de **Reinforcement Learning** aprende por experiencia. Si entrenamos un agente RL usando los scores del alpha-beta como guía, y el agente:

- ✅ **Converge rápido**: Los valores guían bien el aprendizaje
- ✅ **Encuentra jugadas similares**: Los valores son consistentes
- ✅ **Gana consistentemente**: Los valores son efectivos
- ⚠️ **Encuentra jugadas mejores**: Los valores pueden mejorarse

Esto nos permite **validar** si los valores heurísticos son ideales.

## 🚀 Paso a Paso Completo

### Paso 0: Preparación (5 minutos)

```bash
# 1. Clonar y entrar al repositorio
git clone https://github.com/Josecopro/VenceJohnathan3000.git
cd VenceJohnathan3000

# 2. Compilar el proyecto
make clean
make

# 3. Verificar que funcione
./bin/agent_demo

# 4. Instalar dependencias de Python
pip install -r requirements.txt

# 5. Probar la integración Python-C++
cd python_rl
python3 test_wrapper.py
```

Si todo está ✅, continúa al siguiente paso.

---

### Paso 1: Entrenar el Agente RL (10-30 minutos)

El primer agente será entrenado **usando los scores del alpha-beta**:

```bash
cd python_rl

# Entrenamiento rápido para probar (5-10 minutos)
python train.py \
    --algorithm dqn \
    --timesteps 50000 \
    --n-envs 4 \
    --save-path models_test

# Entrenamiento completo para resultados serios (20-30 minutos)
python train.py \
    --algorithm dqn \
    --timesteps 200000 \
    --n-envs 8 \
    --learning-rate 1e-4 \
    --save-path models_full
```

**Parámetros explicados:**
- `--algorithm dqn`: Usa DQN (Deep Q-Network), bueno para espacios discretos
- `--timesteps`: Más pasos = mejor aprendizaje (pero más tiempo)
- `--n-envs`: Entornos paralelos = entrenamiento más rápido
- `--save-path`: Dónde guardar los modelos

**Durante el entrenamiento verás:**
```
---------------------------------
| rollout/            |         |
|    ep_len_mean      | 15.2    |
|    ep_rew_mean      | 42.3    |
| time/               |         |
|    fps              | 1234    |
|    total_timesteps  | 10000   |
---------------------------------
```

- `ep_rew_mean`: Recompensa promedio (debe subir con el tiempo)
- `ep_len_mean`: Duración de episodios
- `fps`: Velocidad de entrenamiento

**Monitorear con TensorBoard (opcional):**
```bash
# En otra terminal
tensorboard --logdir logs
# Abre http://localhost:6006
```

---

### Paso 2: Evaluación Básica (5 minutos)

Una vez entrenado, evalúa el rendimiento:

```bash
# Evaluar contra el agente alpha-beta
python evaluate.py models_full/dqn_final.zip \
    --algorithm dqn \
    --n-games 20 \
    --render
```

**Salida esperada:**
```
==================================================
Game 1/20
==================================================
...tablero...
✅ RL Agent WINS!

==================================================
EVALUATION RESULTS
==================================================
Total games: 20
RL Agent wins: 6 (30.0%)
Opponent wins: 12 (60.0%)
Draws: 2 (10.0%)
```

**Interpretación:**
- 20-40% victorias: RL está aprendiendo, necesita más entrenamiento
- 40-60% victorias: RL es competitivo con alpha-beta
- 60%+ victorias: RL superó al alpha-beta (¡interesante!)

---

### Paso 3: Comparación de Decisiones (Clave) (5 minutos)

Ahora viene lo importante: **comparar las decisiones** de ambos agentes:

```bash
python evaluate.py models_full/dqn_final.zip \
    --algorithm dqn \
    --compare
```

**Salida esperada:**
```
Game State:
==============================
Current Player: 1
Player 1 (orange): 8 gatitos, 0 gatos
Player 2 (gray): 8 gatitos, 0 gatos
==============================
   0  1  2  3  4  5 
0  .  .  .  .  .  . 
1  .  .  .  .  .  . 
2  .  .  .  .  .  . 
3  .  .  .  .  .  . 
4  .  .  .  .  .  . 
5  .  .  .  .  .  . 
==============================

==================================================
MOVE COMPARISON
==================================================

RL Agent choice:
  Position: (2, 3)
  Piece: Gatito
  Alpha-Beta score for this move: 8

Alpha-Beta Agent choice:
  Position: (2, 2)
  Piece: Gatito
  Alpha-Beta score: 10

Score difference: 2
⚠️  RL agent chose a DIFFERENT move from alpha-beta
   Move efficiency: 80.0%
==================================================
```

**Interpretación de la Eficiencia:**

- **Eficiencia = 100%**: RL eligió la misma jugada que alpha-beta (ideal)
- **Eficiencia > 90%**: RL eligió una jugada casi óptima (excelente)
- **Eficiencia 70-90%**: RL eligió una jugada razonable (buena)
- **Eficiencia < 70%**: RL eligió una jugada subóptima (necesita más entrenamiento)

---

### Paso 4: Análisis Estadístico (10 minutos)

Para resultados confiables, compara **múltiples veces**:

```bash
# Comparar 50 veces y guardar resultados
for i in {1..50}; do
    echo "=== Comparación $i ===" >> comparison_results.txt
    python evaluate.py models_full/dqn_final.zip --compare >> comparison_results.txt
    echo "" >> comparison_results.txt
done

# Analizar resultados
grep "Move efficiency" comparison_results.txt | \
    awk '{print $NF}' | sed 's/%//' | \
    awk '{sum+=$1; count++} END {print "Eficiencia promedio:", sum/count "%"}'
```

**Resultados posibles:**

| Eficiencia Promedio | Interpretación | Acción |
|---------------------|----------------|--------|
| > 95% | Los valores alpha-beta son excelentes | Mantener valores actuales |
| 85-95% | Los valores son muy buenos | Considerar ajuste fino |
| 70-85% | Los valores son aceptables | Revisar heurística |
| < 70% | Los valores necesitan mejora | Reajustar valores |

---

### Paso 5: Juego Interactivo (Tiempo Variable)

Ahora puedes jugar partidas y ver los scores en tiempo real:

#### A. Humano vs Alpha-Beta (baseline)

```bash
python play_console.py --player1 human --player2 alphabeta
```

Observa los scores que el alpha-beta considera buenos.

#### B. Humano vs RL

```bash
python play_console.py \
    --player1 human \
    --player2 rl \
    --model2 models_full/dqn_final.zip
```

El RL mostrará el **score alpha-beta** de cada jugada que hace.

#### C. RL vs Alpha-Beta (observación)

```bash
python play_console.py \
    --player1 rl \
    --player2 alphabeta \
    --model1 models_full/dqn_final.zip
```

Observa:
- ¿El RL hace jugadas con scores altos?
- ¿El RL sorprende con jugadas creativas?
- ¿Hay patrones en las victorias/derrotas?

---

### Paso 6: Experimentos Avanzados (Opcional)

#### Experimento 1: Entrenar SIN usar scores alpha-beta

```bash
python train.py \
    --algorithm dqn \
    --timesteps 200000 \
    --no-alpha-beta-reward \
    --save-path models_no_ab
```

Luego compara:
```bash
python evaluate.py models_no_ab/dqn_final.zip --n-games 30
python evaluate.py models_full/dqn_final.zip --n-games 30
```

**Pregunta clave:** ¿El agente con scores alpha-beta aprendió más rápido?

#### Experimento 2: Comparar DQN vs PPO

```bash
# Entrenar con PPO
python train.py \
    --algorithm ppo \
    --timesteps 200000 \
    --save-path models_ppo

# Comparar
python evaluate.py models_dqn/dqn_final.zip --n-games 20
python evaluate.py models_ppo/ppo_final.zip --n-games 20

# Enfrentarlos
python play_console.py \
    --player1 rl --model1 models_dqn/dqn_final.zip \
    --player2 rl --model2 models_ppo/ppo_final.zip
```

---

## 📊 Análisis Final: ¿Son Ideales los Valores?

Después de todos los experimentos, responde:

### 1. Velocidad de Convergencia
- ¿El agente con scores alpha-beta aprendió más rápido?
- ¿Alcanzó mejor rendimiento en menos timesteps?

**Si SÍ**: Los valores guían bien el aprendizaje ✅

### 2. Calidad de Decisiones
- ¿La eficiencia promedio fue > 85%?
- ¿El RL encontró jugadas con scores similares?

**Si SÍ**: Los valores son consistentes ✅

### 3. Resultados de Partidas
- ¿Las partidas con scores altos correlacionan con victorias?
- ¿El RL gana ~50% contra alpha-beta?

**Si SÍ**: Los valores son predictivos ✅

### 4. Sorpresas Positivas
- ¿El RL encontró jugadas mejores que el alpha-beta?
- ¿Descubrió estrategias no consideradas?

**Si SÍ**: Hay margen de mejora en los valores ⚠️

## 🎓 Conclusiones y Próximos Pasos

### Si los valores son ideales:
- ✅ Mantén los valores actuales
- ✅ Documenta la validación realizada
- ✅ Usa el agente RL como benchmark futuro

### Si los valores necesitan mejora:
1. Identifica qué valores están mal calibrados
2. Ajusta los valores en `include/Agent.h`
3. Recompila: `make clean && make`
4. Re-entrena el agente RL
5. Compara resultados

### Mejoras Adicionales:
- Entrenar con más timesteps (500k+)
- Probar diferentes arquitecturas de red
- Implementar self-play entre agentes RL
- Optimizar hiperparámetros con Optuna

## 📝 Reporte Final

Crea un reporte con:

```markdown
# Validación de Valores Alpha-Beta - Boop

## Metodología
- Timesteps entrenados: 200,000
- Algoritmo: DQN
- Partidas evaluadas: 50

## Resultados
- Tasa de victoria RL: 45%
- Eficiencia promedio de jugadas: 87%
- Convergencia: Estable después de 100k steps

## Conclusión
Los valores alpha-beta son **[excelentes/buenos/aceptables/necesitan mejora]**
porque [razones específicas basadas en los datos].

## Recomendaciones
- [Acción 1]
- [Acción 2]
```

## 🎉 ¡Felicitaciones!

Has completado el tutorial completo. Ahora tienes:
- ✅ Un agente RL entrenado
- ✅ Herramientas de evaluación
- ✅ Datos para validar los valores alpha-beta
- ✅ Comprensión del sistema completo

**¿Preguntas o problemas?** Consulta el [README.md](README.md) o abre un issue en GitHub.
