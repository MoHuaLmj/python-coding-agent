import React from 'react';
import { Tabs } from 'antd';
import { CloseOutlined } from '@ant-design/icons';
import Editor from '@monaco-editor/react';
import { useFileStore } from '../../store';
import styles from './CodeEditor.module.css';

export const CodeEditor: React.FC = () => {
  const { openFiles, selectedFile, removeOpenFile, setSelectedFile } = useFileStore();

  if (openFiles.length === 0) {
    return (
      <div className={styles.empty}>
        <p>Open a file to start editing</p>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <Tabs
        type="editable-card"
        activeKey={selectedFile || openFiles[0]}
        onChange={setSelectedFile}
        onEdit={(targetKey, action) => {
          if (action === 'remove') {
            removeOpenFile(targetKey as string);
          }
        }}
        items={openFiles.map((file) => ({
          key: file,
          label: (
            <span className={styles.tabLabel}>
              {file.split('/').pop()}
              <CloseOutlined
                className={styles.closeIcon}
                onClick={(e) => {
                  e.stopPropagation();
                  removeOpenFile(file);
                }}
              />
            </span>
          ),
          children: (
            <div className={styles.editorWrapper}>
              <Editor
                height="100%"
                language="python"
                theme="vs-dark"
                defaultValue={`# ${file}\n\n`}
              />
            </div>
          ),
        }))}
        className={styles.tabs}
      />
    </div>
  );
};