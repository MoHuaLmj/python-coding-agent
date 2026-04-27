import React from 'react';
import { Card, Form, Input, Select, Button, Space, Divider } from 'antd';
import { useLogStore } from '../store';

export const Settings: React.FC = () => {
  const [form] = Form.useForm();

  const handleSave = () => {
    const values = form.getFieldsValue();
    useLogStore.getState().addLog({
      level: 'info',
      source: 'settings',
      message: `Settings saved: ${JSON.stringify(values)}`,
    });
  };

  return (
    <div style={{ padding: 24 }}>
      <h1 style={{ color: '#fff', marginBottom: 24 }}>Settings</h1>

      <Card title="LLM Configuration" style={{ marginBottom: 16 }}>
        <Form form={form} layout="vertical">
          <Form.Item label="Provider" name="provider" initialValue="deepseek">
            <Select
              options={[
                { label: 'DeepSeek', value: 'deepseek' },
                { label: 'OpenAI', value: 'openai' },
                { label: 'Claude', value: 'claude' },
              ]}
            />
          </Form.Item>
          <Form.Item label="API Key" name="apiKey">
            <Input.Password placeholder="Enter API key" />
          </Form.Item>
          <Form.Item label="Base URL" name="baseUrl" initialValue="https://api.deepseek.com">
            <Input placeholder="API base URL" />
          </Form.Item>
          <Form.Item label="Model" name="model" initialValue="deepseek-chat">
            <Input placeholder="Model name" />
          </Form.Item>
        </Form>
      </Card>

      <Card title="gRPC Server" style={{ marginBottom: 16 }}>
        <Form layout="vertical">
          <Form.Item label="Host" name="host" initialValue="localhost">
            <Input />
          </Form.Item>
          <Form.Item label="Port" name="port" initialValue="50051">
            <Input type="number" />
          </Form.Item>
        </Form>
      </Card>

      <Card title="Project Defaults">
        <Form layout="vertical">
          <Form.Item label="Default Working Directory" name="workingDir">
            <Input placeholder="/path/to/projects" />
          </Form.Item>
        </Form>
      </Card>

      <Divider />

      <Space>
        <Button type="primary" onClick={handleSave}>Save Settings</Button>
        <Button>Reset to Defaults</Button>
      </Space>
    </div>
  );
};