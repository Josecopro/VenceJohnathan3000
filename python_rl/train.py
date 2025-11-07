"""
Training script for the Boop RL agent using Stable-Baselines3.
Trains an agent to play Boop using DQN or PPO algorithms.
"""

import argparse
import os
from pathlib import Path
import numpy as np
import torch

from stable_baselines3 import DQN, PPO
from stable_baselines3.common.callbacks import (
    EvalCallback,
    CheckpointCallback,
    CallbackList,
)
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv

from boop_env import make_boop_env


def make_vec_env(n_envs=4, use_opponent=True, use_alpha_beta_reward=True):
    """Create vectorized environments for parallel training."""

    def _init():
        env = make_boop_env(
            use_opponent=use_opponent, use_alpha_beta_reward=use_alpha_beta_reward
        )
        env = Monitor(env)
        return env

    return DummyVecEnv([_init for _ in range(n_envs)])


def train(
    algorithm="dqn",
    total_timesteps=100000,
    learning_rate=1e-4,
    n_envs=4,
    use_opponent=True,
    use_alpha_beta_reward=True,
    save_path="models",
    log_path="logs",
    eval_freq=5000,
    checkpoint_freq=10000,
):
    """
    Train an RL agent to play Boop.

    Args:
        algorithm: 'dqn' or 'ppo'
        total_timesteps: Total training timesteps
        learning_rate: Learning rate for the optimizer
        n_envs: Number of parallel environments
        use_opponent: Train against alpha-beta agent
        use_alpha_beta_reward: Use alpha-beta scores for reward shaping
        save_path: Directory to save models
        log_path: Directory for tensorboard logs
        eval_freq: Frequency of evaluation
        checkpoint_freq: Frequency of checkpoints
    """
    # Create directories
    save_path = Path(save_path)
    log_path = Path(log_path)
    save_path.mkdir(parents=True, exist_ok=True)
    log_path.mkdir(parents=True, exist_ok=True)

    print(f"Training {algorithm.upper()} agent...")
    print(f"Total timesteps: {total_timesteps}")
    print(f"Using opponent: {use_opponent}")
    print(f"Using alpha-beta reward: {use_alpha_beta_reward}")
    print(f"Number of parallel environments: {n_envs}")
    print("-" * 50)

    # Create training environment
    train_env = make_vec_env(n_envs, use_opponent, use_alpha_beta_reward)

    # Create evaluation environment
    eval_env = make_vec_env(1, use_opponent, use_alpha_beta_reward)

    # Create model
    if algorithm.lower() == "dqn":
        model = DQN(
            "MlpPolicy",
            train_env,
            learning_rate=learning_rate,
            buffer_size=50000,
            learning_starts=1000,
            batch_size=128,
            tau=1.0,
            gamma=0.99,
            train_freq=4,
            gradient_steps=1,
            target_update_interval=1000,
            exploration_fraction=0.3,
            exploration_initial_eps=1.0,
            exploration_final_eps=0.05,
            verbose=1,
            tensorboard_log=str(log_path),
        )
    elif algorithm.lower() == "ppo":
        model = PPO(
            "MlpPolicy",
            train_env,
            learning_rate=learning_rate,
            n_steps=2048,
            batch_size=64,
            n_epochs=10,
            gamma=0.99,
            gae_lambda=0.95,
            clip_range=0.2,
            verbose=1,
            tensorboard_log=str(log_path),
        )
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    # Setup callbacks
    eval_callback = EvalCallback(
        eval_env,
        best_model_save_path=str(save_path / f"best_{algorithm}"),
        log_path=str(log_path),
        eval_freq=eval_freq,
        deterministic=True,
        render=False,
        n_eval_episodes=10,
    )

    checkpoint_callback = CheckpointCallback(
        save_freq=checkpoint_freq,
        save_path=str(save_path / "checkpoints"),
        name_prefix=f"{algorithm}_model",
    )

    callback_list = CallbackList([eval_callback, checkpoint_callback])

    # Train the model
    print("\nStarting training...")
    model.learn(total_timesteps=total_timesteps, callback=callback_list)

    # Save final model
    final_model_path = save_path / f"{algorithm}_final.zip"
    model.save(str(final_model_path))
    print(f"\nFinal model saved to: {final_model_path}")

    # Close environments
    train_env.close()
    eval_env.close()

    return model


def main():
    parser = argparse.ArgumentParser(
        description="Train an RL agent to play Boop board game"
    )
    parser.add_argument(
        "--algorithm",
        type=str,
        default="dqn",
        choices=["dqn", "ppo"],
        help="RL algorithm to use",
    )
    parser.add_argument(
        "--timesteps",
        type=int,
        default=100000,
        help="Total timesteps for training",
    )
    parser.add_argument(
        "--learning-rate", type=float, default=1e-4, help="Learning rate"
    )
    parser.add_argument(
        "--n-envs", type=int, default=4, help="Number of parallel environments"
    )
    parser.add_argument(
        "--no-opponent",
        action="store_true",
        help="Don't use alpha-beta opponent (self-play)",
    )
    parser.add_argument(
        "--no-alpha-beta-reward",
        action="store_true",
        help="Don't use alpha-beta scores for reward shaping",
    )
    parser.add_argument(
        "--save-path", type=str, default="models", help="Directory to save models"
    )
    parser.add_argument(
        "--log-path", type=str, default="logs", help="Directory for tensorboard logs"
    )
    parser.add_argument(
        "--eval-freq", type=int, default=5000, help="Evaluation frequency"
    )
    parser.add_argument(
        "--checkpoint-freq", type=int, default=10000, help="Checkpoint frequency"
    )

    args = parser.parse_args()

    train(
        algorithm=args.algorithm,
        total_timesteps=args.timesteps,
        learning_rate=args.learning_rate,
        n_envs=args.n_envs,
        use_opponent=not args.no_opponent,
        use_alpha_beta_reward=not args.no_alpha_beta_reward,
        save_path=args.save_path,
        log_path=args.log_path,
        eval_freq=args.eval_freq,
        checkpoint_freq=args.checkpoint_freq,
    )


if __name__ == "__main__":
    main()
