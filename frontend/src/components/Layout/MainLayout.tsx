import React from 'react';
import { Layout } from 'antd';
import { Outlet } from 'react-router-dom';
import { MainHeader } from './MainHeader';
import { MainSidebar } from './MainSidebar';
import { MainStatusBar } from './MainStatusBar';
import { useUIStore } from '../../store';
import styles from './MainLayout.module.css';

const { Content } = Layout;

export const MainLayout: React.FC = () => {
  const { isSidebarCollapsed } = useUIStore();

  return (
    <Layout className={styles.layout}>
      <MainHeader />
      <Layout>
        <MainSidebar collapsed={isSidebarCollapsed} />
        <Content className={styles.content}>
          <Outlet />
        </Content>
      </Layout>
      <MainStatusBar />
    </Layout>
  );
};

export { MainHeader } from './MainHeader';
export { MainSidebar } from './MainSidebar';
export { MainStatusBar } from './MainStatusBar';