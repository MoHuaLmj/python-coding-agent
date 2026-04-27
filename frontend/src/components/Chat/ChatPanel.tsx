import React, { useRef, useEffect } from 'react';
import { Input, Button, Avatar } from 'antd';
import { SendOutlined, UserOutlined, RobotOutlined } from '@ant-design/icons';
import { useSessionStore } from '../../store';
import type { Message } from '../../types';
import styles from './ChatPanel.module.css';

const roleIcons: Record<string, React.ReactNode> = {
  user: <UserOutlined />,
  assistant: <RobotOutlined />,
  system: <span style={{ fontSize: 12 }}>⚙️</span>,
  tool: <span style={{ fontSize: 12 }}>🔧</span>,
};

const roleColors: Record<string, string> = {
  user: '#007acc',
  assistant: '#4ec9b0',
  system: '#607d8b',
  tool: '#ff9800',
};

export const ChatPanel: React.FC = () => {
  const { currentSession, addMessage } = useSessionStore();
  const [input, setInput] = React.useState('');
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [currentSession?.messages]);

  const handleSend = () => {
    if (!input.trim() || !currentSession) return;

    const message: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content: input.trim(),
      timestamp: Date.now(),
    };

    addMessage(message);
    setInput('');
  };

  const messages = currentSession?.messages || [];

  return (
    <div className={styles.panel}>
      <div className={styles.header}>
        <span className={styles.title}>Chat</span>
      </div>

      <div className={styles.content} ref={listRef}>
        {messages.length === 0 ? (
          <div className={styles.empty}>
            <RobotOutlined style={{ fontSize: 48, color: '#4ec9b0' }} />
            <p>How can I help you today?</p>
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`${styles.message} ${styles[msg.role]}`}
            >
              <Avatar
                icon={roleIcons[msg.role]}
                size="small"
                style={{ backgroundColor: roleColors[msg.role] }}
              />
              <div className={styles.messageContent}>
                <div className={styles.messageHeader}>
                  <span className={styles.roleName}>{msg.role}</span>
                  <span className={styles.timestamp}>
                    {new Date(msg.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                <div className={styles.messageText}>{msg.content}</div>
              </div>
            </div>
          ))
        )}
      </div>

      <div className={styles.inputArea}>
        <Input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onPressEnter={handleSend}
          placeholder="Type your message..."
          suffix={
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSend}
              disabled={!input.trim()}
            />
          }
        />
      </div>
    </div>
  );
};