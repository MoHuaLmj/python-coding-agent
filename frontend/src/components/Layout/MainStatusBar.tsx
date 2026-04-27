import React from 'react';
import { Layout, Tag, Space } from 'antd';
import { SyncOutlined, CheckCircleOutlined, RobotOutlined } from '@ant-design/icons';
import { useAgentStore } from '../../store';
import styles from './MainStatusBar.module.css';

const { Footer } = Layout;

export const MainStatusBar: React.FC = () => {
  const { agents } = useAgentStore();
  const activeAgents = Object.values(agents).filter((a) => a.status !== 'idle');

  return (
    <Footer className={styles.footer}>
      <div className={styles.left}>
        <Space size={12}>
          <Tag icon={<SyncOutlined spin />} color="processing">
            Syncing
          </Tag>
          {activeAgents.length > 0 ? (
            activeAgents.map((agent) => (
              <Tag key={agent.id} icon={<RobotOutlined />} color="cyan">
                {agent.type}: {agent.status}
              </Tag>
            ))
          ) : (
            <span className={styles.idle}>Idle</span>
          )}
        </Space>
      </div>

      <div className={styles.right}>
        <CheckCircleOutlined className={styles.statusIcon} />
        <span>Ready</span>
      </div>
    </Footer>
  );
};