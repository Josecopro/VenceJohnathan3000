# 🚀 Guía Rápida - Boop Game RL

Esta guía te llevará paso a paso desde la compilación hasta entrenar y jugar con el agente de RL.

## ⏱️ Tiempo Estimado: 15-20 minutos

---

## Paso 1: Compilar el Proyecto (2 min)

```bash
# Clonar el repositorio (si no lo has hecho)
git clone https://github.com/Josecopro/VenceJohnathan3000.git
cd VenceJohnathan3000

# Compilar todo
make clean
make
```

**Verificar:** Deberías ver:
- `bin/boop_game` - Juego interactivo
- `bin/agent_demo` - Demo del agente alpha-beta
- `lib/libboop.so` - Librería compartida para Python

---

## Paso 2: Probar el Juego C++ (2 min)

```bash
# Probar el demo del agente
./bin/agent_demo
```

Esto mostrará cómo el agente alpha-beta evalúa el tablero.

---

## Paso 3: Instalar Dependencias de Python (3 min)

```bash
# Instalar dependencias
pip install -r requirements.txt

# Verificar instalación
cd python_rl
python3 -c "import gymnasium, torch, stable_baselines3; print('✅ Todo instalado correctamente!')"
```

---

## Paso 4: Entrenar tu Primer Agente (5-10 min)

```bash
# Entrenar con DQN (más rápido para pruebas)
python train.py --algorithm dqn --timesteps 50000 --n-envs 4

# Para entrenamiento más serio (opcional, toma más tiempo):
# python train.py --algorithm dqn --timesteps 200000 --n-envs 8
```

**Mientras entrena:**
- Verás progreso en la consola
- Los modelos se guardan automáticamente
- Puedes interrumpir con Ctrl+C (los modelos se guardan)

**Nota:** El entrenamiento puede tomar:
- 50k steps: ~5 minutos
- 200k steps: ~15-20 minutos

---

## Paso 5: Evaluar el Agente (2 min)

```bash
# Evaluar rendimiento
python evaluate.py models/dqn_final.zip --n-games 10 --render
```

Verás estadísticas de:
- Victorias del agente RL
- Victorias del agente alpha-beta
- Empates

---

## Paso 6: Comparar con Alpha-Beta (1 min)

```bash
# Comparar una jugada específica
python evaluate.py models/dqn_final.zip --compare
```

Esto muestra:
- ✅ Decisión del agente RL
- 🤖 Decisión del agente alpha-beta
- 📊 Scores de ambas jugadas
- 💯 Eficiencia de la jugada del RL

**Interpretación:**
- Eficiencia > 90%: ¡Excelente! El RL eligió una jugada casi óptima
- Eficiencia 70-90%: Buena, el RL está aprendiendo
- Eficiencia < 70%: Necesita más entrenamiento

---

## Paso 7: Jugar Interactivamente (tiempo variable)

### Opción A: Tú vs Alpha-Beta (clásico)

```bash
python play_console.py --player1 human --player2 alphabeta
```

### Opción B: Tú vs RL (tu agente entrenado)

```bash
python play_console.py --player1 human --player2 rl --model2 models/dqn_final.zip
```

### Opción C: RL vs Alpha-Beta (observar)

```bash
python play_console.py --player1 rl --player2 alphabeta --model1 models/dqn_final.zip
```

**Formato de jugadas:**
```
Tu movimiento: 2,3,g    # Fila 2, columna 3, gatito
Tu movimiento: 4,1,G    # Fila 4, columna 1, gato adulto
```

---

## 🎯 Próximos Pasos (Opcional)

### Entrenamiento Avanzado

```bash
# Entrenar con PPO (más estable)
python train.py --algorithm ppo --timesteps 200000 --n-envs 8

# Entrenar sin usar scores alpha-beta
python train.py --algorithm dqn --timesteps 150000 --no-alpha-beta-reward
```

### Análisis Profundo

```bash
# Comparar múltiples veces
for i in {1..20}; do
    python evaluate.py models/dqn_final.zip --compare
done | tee comparison_results.txt

# Calcular eficiencia promedio
grep "efficiency" comparison_results.txt | awk '{sum+=$NF; count++} END {print "Promedio:", sum/count "%"}'
```

### Monitorear Entrenamiento

```bash
# En otra terminal
tensorboard --logdir logs

# Abre http://localhost:6006 en tu navegador
```

---

## 📊 Resumen de Comandos

| Comando | Propósito |
|---------|-----------|
| `make && make libboop` | Compilar todo |
| `./bin/agent_demo` | Ver demo del alpha-beta |
| `python train.py --algorithm dqn --timesteps 50000` | Entrenar agente rápido |
| `python evaluate.py models/dqn_final.zip --n-games 10` | Evaluar rendimiento |
| `python evaluate.py models/dqn_final.zip --compare` | Comparar con alpha-beta |
| `python play_console.py --player1 human --player2 rl --model2 models/dqn_final.zip` | Jugar contra RL |

---

## ❓ Solución Rápida de Problemas

### Error: "libboop.so not found"
```bash
cd .. && make clean && make libboop
```

### Error: "pip: command not found"
```bash
# Usar pip3
pip3 install -r requirements.txt
```

### Error: "ImportError: gymnasium"
```bash
pip install gymnasium stable-baselines3 torch
```

### El agente no aprende
- Aumenta timesteps: `--timesteps 200000`
- Usa más entornos: `--n-envs 8`
- Prueba otro algoritmo: `--algorithm ppo`

---

## 🎉 ¡Listo!

Ahora tienes:
- ✅ Juego compilado y funcionando
- ✅ Agente RL entrenado
- ✅ Herramientas de evaluación
- ✅ Interfaz de juego

Para más detalles, consulta:
- [README.md](README.md) - Documentación completa
- [python_rl/README.md](python_rl/README.md) - Detalles del sistema RL

---

## 💡 Tip del Día

Para obtener mejores resultados:
1. Entrena por al menos 150k timesteps
2. Usa `--n-envs 8` para entrenamiento paralelo
3. Compara el agente varias veces para obtener estadísticas confiables
4. Experimenta con diferentes profundidades del alpha-beta (3-5)

**¡Disfruta jugando y experimentando con tu agente RL!** 🎮🤖
