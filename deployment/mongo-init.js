// MongoDB 初始化腳本
// 建立非管理員使用者和資料庫

// 切換到 todo_db 資料庫
db = db.getSiblingDB('todo_db');

// 建立應用程式使用者
db.createUser({
  user: 'todo_app_user',
  pwd: 'todo_app_password',
  roles: [
    {
      role: 'readWrite',
      db: 'todo_db'
    }
  ]
});

// 建立 todos collection 並插入範例資料
db.createCollection('todos');

// 插入範例 todo 項目
db.todos.insertMany([
  {
    _id: 'sample-todo-1',
    title: '範例待辦事項 1',
    completed: false
  },
  {
    _id: 'sample-todo-2',
    title: '範例待辦事項 2',
    completed: true
  }
]);

print('MongoDB 初始化完成 - todo_db 資料庫和使用者已建立');