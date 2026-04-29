/**
 * Task progress component - shows step progress bar.
 */

import React from 'react';
import type { Task } from '../../types';
import './Task.css';

interface TaskProgressProps {
  task: Task;
}

export const TaskProgress: React.FC<TaskProgressProps> = ({ task }) => {
  const currentStep = task.currentStep || 0;
  const totalSteps = task.steps?.length || 1;
  const progress = totalSteps > 0 ? (currentStep / totalSteps) * 100 : 0;

  const statusLabels: Record<string, string> = {
    pending: 'Pending',
    running: 'In Progress',
    completed: 'Completed',
    failed: 'Failed',
    cancelled: 'Cancelled',
    paused: 'Paused',
  };

  return (
    <div className="task-progress">
      <div className="task-progress-header">
        <span className="task-progress-title">{statusLabels[task.status] || task.status}</span>
        <span className="task-progress-percent">{Math.round(progress)}%</span>
      </div>

      <div className="task-progress-bar">
        <div
          className={`task-progress-fill ${task.status}`}
          style={{ width: `${progress}%` }}
        />
      </div>

      <div className="task-progress-steps">
        <span>Step {currentStep} of {totalSteps}</span>
      </div>

      {task.steps && task.steps.length > 0 && (
        <div className="task-progress-details">
          <div className="task-step-list">
            {task.steps.map((step, index) => (
              <div
                key={index}
                className={`task-step-item ${index < currentStep ? 'completed' : ''} ${index === currentStep ? 'current' : ''}`}
              >
                <span className="task-step-index">{index + 1}</span>
                <span className="task-step-tool">{step.tool || 'unknown'}</span>
                <span className={`task-step-status ${step.status || 'pending'}`}>
                  {step.status || 'pending'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};