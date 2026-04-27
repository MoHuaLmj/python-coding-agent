import React, { useRef, useEffect } from 'react';
import { Button, Tag } from 'antd';
import { ClearOutlined } from '@ant-design/icons';
import { useLogStore } from '../../store';
import styles from './LogPanel.module.css';

const levelColors: Record<string, string> = {
  info: 'blue',
  warn: 'orange',
  error: 'red',
  debug: 'purple',
};

const levelIcons: Record<string, string> = {
  info: 'ℹ️',
  warn: '⚠️',
  error: '❌',
  debug: '🔍',
};

const getLevelColor = (level: string): string => levelColors[level] ?? 'default';
const getLevelIcon = (level: string): string => levelIcons[level] ?? '📝';

export const LogPanel: React.FC = () => {
  const { logs, clearLogs } = useLogStore();
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [logs]);

  return (
    <div className={styles.panel}>
      <div className={styles.header}>
        <span className={styles.title}>Logs</span>
        <Button
          type="text"
          size="small"
          icon={<ClearOutlined />}
          onClick={clearLogs}
        >
          Clear
        </Button>
      </div>

      <div className={styles.content} ref={listRef}>
        {logs.length === 0 ? (
          <div className={styles.empty}>No logs yet</div>
        ) : (
          logs.map((log) => (
            <div key={log.id} className={styles.logItem}>
              <span className={styles.timestamp}>
                {new Date(log.timestamp).toLocaleTimeString()}
              </span>
              <Tag color={getLevelColor(log.level)} className={styles.levelTag}>
                {getLevelIcon(log.level)} {log.level}
              </Tag>
              <span className={styles.source}>[{log.source}]</span>
              <span className={styles.message}>{log.message}</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
};