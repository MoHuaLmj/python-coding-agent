/**
 * Task list component - displays all tasks.
 */

import React from 'react';
import { useSessionStore } from '../../store';
import type { Task } from '../../types';
import './Task.css';

interface TaskItemProps {
  task: Task;
  onSelect: (task: Task) => void;
  onCancel: (taskId: string) => void;
}

const TaskItem: React.FC<TaskItemProps> = ({ task, onSelect, onCancel }) => {
  const statusColors: Record<string, string> = {
    pending: '#909090',
    running: '#1890ff',
    completed: '#52c41a',
    failed: '#ff4d4f',
    cancelled: '#faad14',
    paused: '#faad14',
  };

  return (
    <div className="task-item" onClick={() => onSelect(task)}>
      <div className="task-item-header">
        <span className="task-type">{task.type}</span>
        <span
          className="task-status"
          style={{ backgroundColor: statusColors[task.status] || '#909090' }}
        >
          {task.status}
        </span>
      </div>
      <div className="task-description">{task.description}</div>
      <div className="task-item-footer">
        <span className="task-id">ID: {task.id.substring(0, 8)}...</span>
        {task.status === 'running' && (
          <button
            className="task-cancel-btn"
            onClick={(e) => {
              e.stopPropagation();
              onCancel(task.id);
            }}
          >
            Cancel
          </button>
        )}
      </div>
    </div>
  );
};

interface TaskListProps {
  onSelectTask?: (task: Task) => void;
}

export const TaskList: React.FC<TaskListProps> = ({ onSelectTask }) => {
  const tasks = useSessionStore((state) => state.currentSession?.tasks || []);
  const updateTask = useSessionStore((state) => state.updateTask);

  const handleSelect = (task: Task) => {
    onSelectTask?.(task);
  };

  const handleCancel = (taskId: string) => {
    updateTask(taskId, { status: 'cancelled' });
  };

  if (tasks.length === 0) {
    return (
      <div className="task-list-empty">
        <p>No tasks yet</p>
      </div>
    );
  }

  return (
    <div className="task-list">
      <div className="task-list-header">
        <h3>Tasks</h3>
        <span className="task-count">{tasks.length}</span>
      </div>
      <div className="task-list-content">
        {tasks.map((task) => (
          <TaskItem
            key={task.id}
            task={task}
            onSelect={handleSelect}
            onCancel={handleCancel}
          />
        ))}
      </div>
    </div>
  );
};