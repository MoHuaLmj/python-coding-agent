import React, { useState } from 'react';
import { Layout, Tabs, Button } from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { CodeEditor, ChatPanel, LogPanel } from '../components';
import { useFileStore } from '../store';
import styles from './Workspace.module.css';

const { Content } = Layout;

export const Workspace: React.FC = () => {
  const { addOpenFile } = useFileStore();
  const [activeTab, setActiveTab] = useState('editor');

  const handleNewFile = () => {
    addOpenFile(`/tmp/new-file-${Date.now()}.py`);
  };

  return (
    <Content className={styles.content}>
      <div className={styles.main}>
        <div className={styles.editorArea}>
          <div className={styles.editorHeader}>
            <Tabs
              activeKey={activeTab}
              onChange={setActiveTab}
              items={[
                { key: 'editor', label: 'Editor' },
                { key: 'chat', label: 'Chat' },
                { key: 'logs', label: 'Logs' },
              ]}
            />
            <Button
              type="text"
              icon={<PlusOutlined />}
              onClick={handleNewFile}
            />
          </div>
          <div className={styles.panelContainer}>
            {activeTab === 'editor' && <CodeEditor />}
            {activeTab === 'chat' && <ChatPanel />}
            {activeTab === 'logs' && <LogPanel />}
          </div>
        </div>
      </div>
    </Content>
  );
};