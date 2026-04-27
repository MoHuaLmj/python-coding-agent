import React from 'react';
import { Layout, Button, Space, Input, Dropdown } from 'antd';
import {
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  PlayCircleOutlined,
  PauseCircleOutlined,
  StopOutlined,
  SettingOutlined,
} from '@ant-design/icons';
import { useUIStore } from '../../store';
import styles from './MainHeader.module.css';

const { Header } = Layout;

export const MainHeader: React.FC = () => {
  const { toggleSidebar, isSidebarCollapsed } = useUIStore();

  const controlItems = [
    { key: 'pause', icon: <PauseCircleOutlined />, label: 'Pause' },
    { key: 'stop', icon: <StopOutlined />, label: 'Stop' },
    { key: 'resume', icon: <PlayCircleOutlined />, label: 'Resume' },
  ];

  return (
    <Header className={styles.header}>
      <div className={styles.left}>
        <Button
          type="text"
          icon={isSidebarCollapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
          onClick={toggleSidebar}
          className={styles.menuBtn}
        />
        <span className={styles.title}>Coding Agent</span>
      </div>

      <div className={styles.center}>
        <Input.Search
          placeholder="What would you like me to do?"
          className={styles.search}
          size="large"
        />
      </div>

      <div className={styles.right}>
        <Space>
          <Dropdown menu={{ items: controlItems }} placement="bottomRight">
            <Button icon={<PlayCircleOutlined />}>Control</Button>
          </Dropdown>
          <Button icon={<SettingOutlined />} />
        </Space>
      </div>
    </Header>
  );
};