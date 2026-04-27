import React from 'react';
import { Layout, Tabs, Tree, Empty } from 'antd';
import {
  FileOutlined,
  RobotOutlined,
  HistoryOutlined,
  FolderOpenOutlined,
} from '@ant-design/icons';
import type { DataNode } from 'antd/es/tree';
import { useUIStore, useFileStore } from '../../store';
import type { FileTreeNode } from '../../types';
import styles from './MainSidebar.module.css';

const { Sider } = Layout;

interface MainSidebarProps {
  collapsed: boolean;
}

function buildTreeData(nodes: FileTreeNode[]): DataNode[] {
  return nodes.map((node) => ({
    key: node.path,
    title: node.name,
    icon: node.isDirectory ? <FileOutlined /> : undefined,
    children: node.children ? buildTreeData(node.children) : undefined,
  }));
}

export const MainSidebar: React.FC<MainSidebarProps> = ({ collapsed }) => {
  const { activePanel, setActivePanel } = useUIStore();
  const { fileTree } = useFileStore();

  const treeData: DataNode[] = fileTree.length > 0
    ? buildTreeData(fileTree)
    : [
        { key: 'empty', title: 'No project open', icon: <FolderOpenOutlined /> },
      ];

  const tabItems = [
    {
      key: 'files',
      label: (
        <span>
          <FileOutlined /> Files
        </span>
      ),
      children: (
        <div className={styles.tabContent}>
          <Tree
            showIcon
            defaultExpandAll
            treeData={treeData}
            className={styles.tree}
          />
        </div>
      ),
    },
    {
      key: 'agent',
      label: (
        <span>
          <RobotOutlined /> Agent
        </span>
      ),
      children: (
        <div className={styles.tabContent}>
          <Empty description="No active agents" image={Empty.PRESENTED_IMAGE_SIMPLE} />
        </div>
      ),
    },
    {
      key: 'history',
      label: (
        <span>
          <HistoryOutlined /> History
        </span>
      ),
      children: (
        <div className={styles.tabContent}>
          <Empty description="No history yet" image={Empty.PRESENTED_IMAGE_SIMPLE} />
        </div>
      ),
    },
  ];

  return (
    <Sider
      width={280}
      collapsedWidth={0}
      collapsed={collapsed}
      className={styles.sider}
    >
      <Tabs
        activeKey={activePanel}
        onChange={(key) => setActivePanel(key as 'files' | 'agent' | 'history')}
        items={tabItems}
        className={styles.tabs}
      />
    </Sider>
  );
};