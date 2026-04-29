/**
 * Task controls component - pause/resume/terminate controls.
 */

import React, { useState } from 'react';
import { useSessionStore } from '../../store';
import { grpcClient } from '../../services/grpc/client';
import type { Task } from '../../types';
import './Task.css';

interface TaskControlsProps {
  task: Task;
}

export const TaskControls: React.FC<TaskControlsProps> = ({ task }) => {
  const [isLoading, setIsLoading] = useState(false);
  const updateTask = useSessionStore((state) => state.updateTask);

  const handlePause = async () => {
    setIsLoading(true);
    try {
      await grpcClient.pauseTask(task.id);
      updateTask(task.id, { status: 'paused' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleResume = async () => {
    setIsLoading(true);
    try {
      await grpcClient.resumeTask(task.id);
      updateTask(task.id, { status: 'running' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancel = async () => {
    setIsLoading(true);
    try {
      await grpcClient.cancelTask(task.id);
      updateTask(task.id, { status: 'cancelled' });
    } finally {
      setIsLoading(false);
    }
  };

  const isRunning = task.status === 'running';
  const isPaused = task.status === 'paused';
  const isPending = task.status === 'pending';
  const canPause = isRunning;
  const canResume = isPaused;
  const canCancel = isRunning || isPaused || isPending;

  return (
    <div className="task-controls">
      <div className="task-controls-header">
        <span className="task-controls-title">Task Controls</span>
      </div>

      <div className="task-controls-content">
        <div className="task-info">
          <div className="task-info-row">
            <span className="task-info-label">Type:</span>
            <span className="task-info-value">{task.type}</span>
          </div>
          <div className="task-info-row">
            <span className="task-info-label">Status:</span>
            <span className="task-info-value">{task.status}</span>
          </div>
          <div className="task-info-row">
            <span className="task-info-label">ID:</span>
            <span className="task-info-value">{task.id.substring(0, 8)}...</span>
          </div>
        </div>

        <div className="task-controls-buttons">
          {canPause && (
            <button
              className="task-control-btn pause"
              onClick={handlePause}
              disabled={isLoading}
            >
              Pause
            </button>
          )}

          {canResume && (
            <button
              className="task-control-btn resume"
              onClick={handleResume}
              disabled={isLoading}
            >
              Resume
            </button>
          )}

          {canCancel && (
            <button
              className="task-control-btn cancel"
              onClick={handleCancel}
              disabled={isLoading}
            >
              Cancel
            </button>
          )}
        </div>
      </div>

      {task.error && (
        <div className="task-error">
          <span className="task-error-label">Error:</span>
          <span className="task-error-message">{task.error}</span>
        </div>
      )}
    </div>
  );
};