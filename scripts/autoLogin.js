// ==UserScript==
// @name         Boss登录助手 - 账号管理和自动登录
// @namespace    http://tampermonkey.net/
// @version      2.9.7
// @description  支持拖动的炫酷账号选择、管理和自动登录功能
// @author       You
// @include        http://*:30000/saas-industry/*
// @include        http://*:32535/industry/*
// @include        http://*:31776/industry/*
// @include        http://*:30071/*
// @grant        GM_setValue
// @grant        GM_getValue
// @grant        GM_registerMenuCommand
// @require      https://cdn.jsdelivr.net/npm/sweetalert2@11
// @require      https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/js/all.min.js
// ==/UserScript==

(function () {
  "use strict";
  //初始化账号信息
  const initAccountData = {
    "172.18.163.52:30000/saas-industry/": {
      120052: {
        accounts: [
          {
            username: "test001",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
        ],
        remark: "重庆中医院",
      },
      "005350": {
        accounts: [
          {
            username: "test001",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
          {
            username: "test999",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
          {
            username: "15695912345",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
        ],
        remark: "华西医院",
      },
      120022: {
        accounts: [
          {
            username: "2056",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
        ],
        remark: "职防院",
      },
      120014: {
        accounts: [
          {
            username: "byp001",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
        ],
        remark: "自贡",
      },
    },
    "172.18.163.138:30000/saas-industry/": {
      "005340": {
        accounts: [
          {
            username: "15396005467",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
        ],
        remark: "138环境",
      },
    },
    "172.18.163.92:30000/saas-industry/": {
      "000048": {
        accounts: [
          {
            username: "fy002",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
        ],
        remark: "138环境",
      },
    },
    "172.18.166.25:30071/index.html": {
      110235: {
        accounts: [
          {
            username: "xy001",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
          {
            username: "fy001",
            password: "123@admin",
            addedTime: "苏老板牛逼",
          },
        ],
        remark: "demo",
      },
    },
  };
  // 配置
  const CONFIG = {
    storageKey: "loginAccountData",
    defaultPasswordKey: "defaultPassword",
    autoLoginDelay: 500, //触发登入延迟
    checkInterval: 500,
    defaultPosition: { x: 20, y: 80 },
    minimizedKey: "accountManagerMinimized",
    maxAccountsPerGroup: 10,
    searchDebounceDelay: 300,
    virtualScroll: {
      itemHeight: 70,
      bufferSize: 5,
    },
  };

  // 账号管理类
  class AccountManager {
    constructor() {
      this.currentFullPath = window.location.host + window.location.pathname;
      this.accounts = this.loadAccounts();
      this.defaultPassword = GM_getValue(CONFIG.defaultPasswordKey, "");
      this.isMinimized = GM_getValue(CONFIG.minimizedKey, false);
      this.isDragging = false;
      this.dragOffset = { x: 0, y: 0 };
      this.searchTerm = "";
      this.searchTimeout = null;
      this.allExpanded = false;
      this.lastClickTime = 0;
      this.clickThreshold = 300; // 点击时间阈值
      this.dragThreshold = 5; // 拖动距离阈值
      this.dragStartPos = { x: 0, y: 0 };
      this.virtualScrollData = {
        visibleStart: 0,
        visibleEnd: 0,
        totalHeight: 0,
        scrollTop: 0,
      };
      this.init();
    }

    // 初始化
    init() {
      this.createUI();
      this.waitForLoginForm().then(() => {
        this.injectAccountSelector();
        this.bindEvents();
        this.fixOriginalButtons();
      });
      this.registerMenuCommands();
    }

    // 修复原登录按钮样式
    fixOriginalButtons() {
      const originalLoginButtons = document.querySelectorAll(
        ".el-button.login-btn:not([data-v-573bdaba])"
      );
      originalLoginButtons.forEach((button) => {
        button.classList.remove("account-selector-btn");
      });

      const ourButtons = document.querySelectorAll(
        ".account-selector-container .account-btn"
      );
      ourButtons.forEach((button) => {
        button.classList.add("account-selector-btn");
      });
    }

    // ai好帮手
    batchUpdateAccountData(originData, batchData) {
      // 深拷贝原始数据，避免修改原对象
      const newData = JSON.parse(JSON.stringify(originData));

      // 1. 遍历传入的批量数据的每个主机节点
      Object.entries(batchData).forEach(([hostKey, orgMap]) => {
        // 主机节点不存在则创建空对象
        if (!newData[hostKey]) {
          newData[hostKey] = {};
        }

        // 2. 遍历当前主机下的每个机构
        Object.entries(orgMap).forEach(([orgId, orgData]) => {
          const { remark: newRemark, accounts: newAccounts = [] } = orgData;
          // 机构节点不存在则初始化（保留原有remark逻辑）
          const originOrgData = newData[hostKey][orgId] || {
            accounts: [],
            remark: "未备注",
          };
          // 确定最终remark：传入值 > 原始值 > 默认值
          const finalRemark = newRemark ?? originOrgData.remark;
          // 初始化机构节点（保留原有账户列表）
          newData[hostKey][orgId] = {
            ...originOrgData,
            remark: finalRemark,
            accounts: [...originOrgData.accounts], // 深拷贝原有账户，避免引用污染
          };

          // 3. 遍历当前机构下的每个待更新账户
          newAccounts.forEach((newAccount) => {
            // 校验账户必填项
            if (!newAccount?.username) {
              console.warn(`跳过无效账户（缺失username）：`, newAccount);
              return;
            }

            // 查找是否存在相同username的账户
            const accountList = newData[hostKey][orgId].accounts;
            const targetIndex = accountList.findIndex(
              (item) => item.username === newAccount.username
            );

            // 4. 存在则替换（保留原有字段，覆盖新字段），不存在则新增
            if (targetIndex > -1) {
              newData[hostKey][orgId].accounts[targetIndex] = {
                ...accountList[targetIndex], // 保留原有addedTime等字段
                ...newAccount, // 覆盖新传入的字段（如password）
              };
            } else {
              // 新增账户，补充默认addedTime（未传入时用当前时间）
              newData[hostKey][orgId].accounts.push({
                addedTime: newAccount.addedTime || new Date().toLocaleString(),
                ...newAccount,
              });
            }
          });
        });
      });

      return newData;
    }

    // 加载账号数据
    loadAccounts() {
      const data = GM_getValue(CONFIG.storageKey, "{}");
      try {
        const allAccounts = JSON.parse(data);
        if (!allAccounts[this.currentFullPath]) {
          allAccounts[this.currentFullPath] = {};
        }
        return this.batchUpdateAccountData(initAccountData, allAccounts);
      } catch (e) {
        console.error("加载账号数据失败:", e);
        return { [this.currentFullPath]: {} };
      }
    }

    // 保存账号数据
    saveAccounts() {
      GM_setValue(CONFIG.storageKey, JSON.stringify(this.accounts));
    }

    // 获取当前全路径的账号数据
    getCurrentPathAccounts() {
      if (!this.accounts[this.currentFullPath]) {
        this.accounts[this.currentFullPath] = {};
      }
      return this.accounts[this.currentFullPath];
    }

    // 获取账号组
    getAccountGroup(mainAccount) {
      const currentPathAccounts = this.getCurrentPathAccounts();
      return currentPathAccounts[mainAccount] || null;
    }

    // 获取所有主账号列表
    getMainAccountList() {
      const currentPathAccounts = this.getCurrentPathAccounts();
      const mainAccountList = Object.keys(currentPathAccounts);

      return mainAccountList.map((mainAccount) => {
        const accountGroup = this.getAccountGroup(mainAccount);
        const remark =
          accountGroup && accountGroup.remark ? accountGroup.remark : "";
        return {
          mainAccount: mainAccount,
          remark: remark,
        };
      });
    }

    // 等待登录表单加载
    waitForLoginForm() {
      return new Promise((resolve) => {
        const checkForm = () => {
          const loginBox = document.querySelector(".login-box"); //一体化环境
          const loginBox2 = document.querySelector(".login-form"); //demo01环境
          if (loginBox || loginBox2) {
            resolve();
          } else {
            setTimeout(checkForm, CONFIG.checkInterval);
          }
        };
        checkForm();
      });
    }

    // 创建统一UI样式 - 修复最小化样式为圆形
    createUI() {
      const style = document.createElement("style");
      style.textContent = `
                .account-selector-container{
                    position:fixed;
                    top:${CONFIG.defaultPosition.y}px;
                    left:${CONFIG.defaultPosition.x}px;
                    z-index:10000;
                    background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
                    border:none;
                    border-radius:16px;
                    padding:0;
                    box-shadow:0 10px 30px rgba(0,0,0,0.3),0 0 0 1px rgba(255,255,255,0.1);
                    min-width:320px;
                    max-width:400px;
                    font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;
                    backdrop-filter:blur(10px);
                    overflow:hidden;
                    cursor:move;
                    transition:all .3s cubic-bezier(.4,0,.2,1)
                }
                .account-selector-container:hover{
                    transform:translateY(-2px);
                    box-shadow:0 15px 40px rgba(0,0,0,0.4),0 0 0 1px rgba(255,255,255,0.2)
                }
                .account-selector-container:active{
                    cursor:grabbing
                }
                .account-selector-container.minimized{
                    width:50px;
                    height:50px;
                    min-width:50px;
                    border-radius:50%;
                    cursor:pointer;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
                    box-shadow:0 8px 25px rgba(102,126,234,0.4);
                    transition:all 0.3s cubic-bezier(0.4,0,0.2,1)
                }
                .account-selector-container.minimized:hover{
                    transform:scale(1.1);
                    box-shadow:0 12px 35px rgba(102,126,234,0.6)
                }
                .account-selector-container.minimized .account-selector-body,
                .account-selector-container.minimized .action-buttons{
                    display:none
                }
                .account-selector-header{
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                    padding:20px 20px 15px;
                    background:rgba(0,0,0,0.2);
                    color:white;
                    position:relative
                }
                .account-selector-header::after{
                    content:'';
                    position:absolute;
                    bottom:0;
                    left:20px;
                    right:20px;
                    height:1px;
                    background:linear-gradient(90deg,transparent,rgba(255,255,255,0.3),transparent)
                }
                .account-selector-title{
                    font-weight:600;
                    font-size:18px;
                    display:flex;
                    align-items:center;
                    gap:10px
                }
                .header-controls{
                    display:flex;
                    align-items:center;
                    gap:8px
                }
                .account-selector-container.minimized .account-selector-header{
                    padding:0;
                    width:100%;
                    height:100%;
                    background:transparent;
                    cursor:pointer;
                    display:flex;
                    align-items:center;
                    justify-content:center
                }
                .account-selector-container.minimized .account-selector-header::after{
                    display:none
                }
                .account-selector-container.minimized .account-selector-title{
                    margin:0;
                    font-size:24px;
                    opacity:0.9;
                    cursor:pointer;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    width:100%;
                    height:100%
                }
                .account-selector-container.minimized .header-controls{
                    display:none
                }
                .account-selector-container.minimized .account-selector-title i{
                    cursor:pointer;
                    transition:all .3s ease;
                    font-size:24px
                }
                .account-selector-container.minimized .account-selector-title i:hover{
                    transform:scale(1.2);
                    color:#ffd93d
                }
                .btn{
                    padding:8px 16px;
                    border:none;
                    border-radius:12px;
                    cursor:pointer;
                    font-weight:600;
                    font-size:13px;
                    transition:all .3s cubic-bezier(.4,0,.2,1);
                    display:flex;
                    align-items:center;
                    gap:6px;
                    text-decoration:none;
                    position:relative;
                    overflow:hidden
                }
                .btn::before{
                    content:'';
                    position:absolute;
                    top:0;
                    left:-100%;
                    width:100%;
                    height:100%;
                    background:linear-gradient(90deg,transparent,rgba(255,255,255,0.2),transparent);
                    transition:left .5s
                }
                .btn:hover::before{
                    left:100%
                }
                .btn:hover{
                    transform:translateY(-2px);
                    box-shadow:0 8px 20px rgba(0,0,0,0.3)
                }
                .btn:active{
                    transform:translateY(0)
                }
                .btn i{
                    font-size:12px
                }
                .btn-primary{
                    background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
                    color:white;
                    box-shadow:0 4px 12px rgba(102,126,234,0.4)
                }
                .btn-secondary{
                    background:linear-gradient(135deg,#f093fb 0%,#f5576c 100%);
                    color:white;
                    box-shadow:0 4px 12px rgba(245,87,108,0.4)
                }
                .btn-success{
                    background:linear-gradient(135deg,#4facfe 0%,#00f2fe 100%);
                    color:white;
                    box-shadow:0 4px 12px rgba(79,172,254,0.4)
                }
                .btn-warning{
                    background:linear-gradient(135deg,#5ee7df 0%,#b490ca 100%);
                    color:white;
                    box-shadow:0 4px 12px rgba(94,231,223,0.4)
                }
                .btn-danger{
                    background:linear-gradient(135deg,#ff6b6b 0%,#ee5a24 100%);
                    color:white;
                    box-shadow:0 4px 12px rgba(255,107,107,0.4)
                }
                .btn-outline{
                    background:transparent;
                    color:white;
                    border:1px solid rgba(255,255,255,0.3);
                    box-shadow:none
                }
                .btn-outline:hover{
                    background:rgba(255,255,255,0.1);
                    box-shadow:0 4px 12px rgba(255,255,255,0.2)
                }
                .btn-sm{
                    padding:6px 12px;
                    font-size:12px
                }
                .btn-sm i{
                    font-size:11px
                }
                .btn-icon{
                    padding:8px;
                    width:32px;
                    height:32px;
                    justify-content:center
                }
                .btn-group-compact{
                    display:flex;
                    gap:6px;
                    align-items:center
                }
                .account-selector-body{
                    padding:20px;
                    background:rgba(255,255,255,0.95);
                    max-height:500px;
                    overflow-y:auto
                }
                .search-container{
                    margin-bottom:20px;
                    position:relative
                }
                .search-input{
                    width:100%;
                    padding:12px 50px 12px 15px;
                    border:1px solid rgba(102,126,234,0.2);
                    border-radius:12px;
                    font-size:14px;
                    transition:all .3s ease;
                    box-sizing:border-box;
                    font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;
                    background:white;
                    box-shadow:0 2px 8px rgba(0,0,0,0.1)
                }
                .search-input:focus{
                    outline:none;
                    border-color:#667eea;
                    box-shadow:0 0 0 3px rgba(102,126,234,0.1),0 4px 12px rgba(102,126,234,0.2)
                }
                .search-actions{
                    position:absolute;
                    right:8px;
                    top:50%;
                    transform:translateY(-50%);
                    display:flex;
                    gap:4px;
                    align-items:center
                }
                .search-btn{
                    background:none;
                    border:none;
                    color:#667eea;
                    cursor:pointer;
                    padding:6px;
                    border-radius:6px;
                    transition:all .3s ease;
                    display:flex;
                    align-items:center;
                    justify-content:center
                }
                .search-btn:hover{
                    background:rgba(102,126,234,0.1);
                    transform:scale(1.1)
                }
                .search-btn.search{
                    color:#4CAF50
                }
                .search-btn.clear{
                    color:#f44336
                }
                .account-selector-group{
                    margin-bottom:16px;
                    background:white;
                    border-radius:12px;
                    overflow:hidden;
                    box-shadow:0 2px 8px rgba(0,0,0,0.1);
                    transition:all .3s cubic-bezier(.4,0,.2,1)
                }
                .account-selector-group:hover{
                    transform:translateY(-2px);
                    box-shadow:0 6px 20px rgba(0,0,0,0.15)
                }
                .account-group-header{
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                    padding:16px 20px;
                    background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
                    color:white;
                    cursor:pointer;
                    font-weight:500;
                    transition:all .3s ease
                }
                .account-group-header:hover{
                    background:linear-gradient(135deg,#764ba2 0%,#667eea 100%)
                }
                .account-group-info{
                    flex:1;
                    display:flex;
                    flex-direction:column;
                    gap:6px
                }
                .account-group-name{
                    display:flex;
                    align-items:center;
                    gap:10px;
                    font-size:15px;
                    font-weight:600
                }
                .account-group-remark{
                    font-size:12px;
                    opacity:0.9;
                    font-style:italic;
                    max-width:220px;
                    overflow:hidden;
                    text-overflow:ellipsis;
                    white-space:nowrap
                }
                .account-count{
                    background:rgba(255,255,255,0.2);
                    padding:4px 10px;
                    border-radius:12px;
                    font-size:12px;
                    font-weight:600
                }
                .account-group-actions{
                    display:flex;
                    align-items:center;
                    gap:8px
                }
                .account-list{
                    max-height:0;
                    overflow:hidden;
                    transition:max-height .4s cubic-bezier(.4,0,.2,1);
                    background:#f8f9fa
                }
                .account-list.expanded{
                    max-height:400px;
                    overflow-y:auto
                }
                .account-item{
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                    padding:16px 20px;
                    border-bottom:1px solid rgba(0,0,0,0.05);
                    transition:all .3s ease;
                    animation:slideIn .3s ease
                }
                @keyframes slideIn{
                    from{opacity:0;transform:translateX(-10px)}
                    to{opacity:1;transform:translateX(0)}
                }
                .account-item:hover{
                    background:rgba(102,126,234,0.03);
                    transform:translateX(4px)
                }
                .account-item:last-child{
                    border-bottom:none
                }
                .account-info{
                    flex:1
                }
                .account-username{
                    font-weight:600;
                    color:#2d3748;
                    margin-bottom:4px;
                    font-size:14px
                }
                .account-added{
                    font-size:11px;
                    color:#718096
                }
                .account-actions{
                    display:flex;
                    gap:8px
                }
                .action-buttons{
                    display:flex;
                    gap:12px;
                    padding:20px;
                    background:rgba(255,255,255,0.98);
                    border-top:1px solid rgba(0,0,0,0.1)
                }
                .action-buttons .btn{
                    flex:1;
                    padding:14px;
                    font-size:14px;
                    justify-content:center
                }
                .empty-state{
                    text-align:center;
                    padding:40px 20px;
                    color:#718096
                }
                .empty-state i{
                    font-size:48px;
                    margin-bottom:16px;
                    opacity:0.5
                }
                .empty-state p{
                    margin:0;
                    font-size:14px;
                    line-height:1.5
                }
                .show-more-btn{
                    width:100%;
                    padding:12px;
                    background:rgba(102,126,234,0.05);
                    color:#667eea;
                    border:none;
                    border-radius:8px;
                    cursor:pointer;
                    font-size:13px;
                    font-weight:600;
                    transition:all .3s ease;
                    margin:8px 0
                }
                .show-more-btn:hover{
                    background:rgba(102,126,234,0.1);
                    transform:translateY(-1px)
                }
                .search-highlight{
                    background:linear-gradient(135deg,#FFD93D 0%,#FF6B6B 100%);
                    padding:2px 4px;
                    border-radius:4px;
                    color:#2d3748;
                    font-weight:600;
                    box-shadow:0 2px 4px rgba(0,0,0,0.1)
                }
                .account-selector-body::-webkit-scrollbar,
                .account-list::-webkit-scrollbar{
                    width:6px
                }
                .account-selector-body::-webkit-scrollbar-track,
                .account-list::-webkit-scrollbar-track{
                    background:rgba(0,0,0,0.05);
                    border-radius:3px
                }
                .account-selector-body::-webkit-scrollbar-thumb,
                .account-list::-webkit-scrollbar-thumb{
                    background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
                    border-radius:3px
                }
                .account-manager-dialog .swal2-popup{
                    border-radius:16px!important;
                    padding:0!important;
                    overflow:hidden!important;
                    background:linear-gradient(135deg,#667eea 0%,#764ba2 100%)!important;
                    font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif!important
                }
                .account-manager-dialog .swal2-title{
                    color:white!important;
                    font-weight:600!important;
                    font-size:20px!important;
                    padding:24px 24px 16px!important;
                    margin:0!important;
                    background:rgba(0,0,0,0.2)!important
                }
                .account-manager-dialog .swal2-html-container{
                    margin:0!important;
                    padding:0!important
                }
                .account-manager-dialog .swal2-close{
                    color:white!important;
                    font-size:24px!important
                }
                .account-manager-form{
                    padding:24px!important;
                    background:white!important;
                    border-radius:0 0 16px 16px!important
                }
                .form-group{
                    margin-bottom:20px!important
                }
                .form-label{
                    display:block!important;
                    margin-bottom:8px!important;
                    font-weight:600!important;
                    color:#2d3748!important;
                    font-size:14px!important
                }
                .form-input,.form-textarea,.main-account-select{
                    width:100%!important;
                    padding:12px 16px!important;
                    border:1px solid rgba(102,126,234,0.2)!important;
                    border-radius:12px!important;
                    font-size:14px!important;
                    transition:all .3s ease!important;
                    box-sizing:border-box!important;
                    font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif!important;
                    background:white!important;
                    box-shadow:0 2px 8px rgba(0,0,0,0.05)!important
                }
                .form-input:focus,.form-textarea:focus,.main-account-select:focus{
                    outline:none!important;
                    border-color:#667eea!important;
                    box-shadow:0 0 0 3px rgba(102,126,234,0.1),0 4px 12px rgba(102,126,234,0.1)!important
                }
                .form-textarea{
                    resize:vertical!important;
                    min-height:80px!important
                }
                .password-input-container{
                    position:relative!important
                }
                .password-toggle{
                    position:absolute!important;
                    right:12px!important;
                    top:50%!important;
                    transform:translateY(-50%)!important;
                    background:none!important;
                    border:none!important;
                    color:#667eea!important;
                    cursor:pointer!important;
                    padding:6px!important;
                    border-radius:6px!important;
                    transition:all .3s ease!important
                }
                .password-toggle:hover{
                    background:rgba(102,126,234,0.1)!important
                }
                .form-actions{
                    display:flex!important;
                    gap:12px!important;
                    margin-top:24px!important
                }
                .form-actions .btn{
                    flex:1!important;
                    padding:14px!important;
                    font-size:14px!important;
                    justify-content:center!important
                }
                .default-password-section{
                    background:#f7fafc;
                    padding:20px;
                    border-radius:12px;
                    margin-bottom:20px;
                    border:1px solid rgba(102,126,234,0.1)
                }
                .default-password-section h4{
                    margin:0 0 12px 0;
                    font-size:15px;
                    color:#2d3748;
                    font-weight:600
                }
                .default-password-actions{
                    display:flex;
                    gap:12px;
                    margin-top:12px
                }
                .default-password-actions .btn{
                    flex:1;
                    padding:10px;
                    font-size:13px;
                    justify-content:center
                }
                .main-account-input-group{
                    display:flex;
                    gap:12px;
                    align-items:center
                }
                .main-account-input-group .main-account-select,.main-account-input-group .form-input{
                    flex:1
                }
                .main-account-or{
                    color:#718096;
                    font-size:14px;
                    white-space:nowrap;
                    font-weight:500
                }
                .drag-handle,.minimize-btn,.expand-all-btn{
                    background:none;
                    border:none;
                    color:white;
                    cursor:pointer;
                    padding:8px;
                    border-radius:8px;
                    transition:all .3s ease
                }
                .drag-handle:hover,.minimize-btn:hover,.expand-all-btn:hover{
                    background:rgba(255,255,255,0.1);
                    transform:scale(1.1)
                }
                .toggle-btn{
                    background:none;
                    border:none;
                    color:white;
                    cursor:pointer;
                    transition:all .3s ease;
                    padding:8px;
                    border-radius:8px
                }
                .toggle-btn:hover{
                    background:rgba(255,255,255,0.1);
                    transform:scale(1.1)
                }
                .toggle-btn i{
                    transition:transform .3s ease
                }
                .swal2-toast{
                    border-radius:12px!important;
                    font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif!important
                }
                .virtual-scroll-container {
                    position: relative;
                    overflow: hidden;
                }
                .virtual-scroll-content {
                    position: relative;
                }
                .virtual-scroll-item {
                    position: absolute;
                    width: 100%;
                    left: 0;
                }
            `;
      document.head.appendChild(style);
    }

    // 注入账号选择器
    injectAccountSelector() {
      const existingContainer = document.querySelector(
        ".account-selector-container"
      );
      if (existingContainer) {
        existingContainer.remove();
      }

      const container = document.createElement("div");
      container.className = `account-selector-container ${
        this.isMinimized ? "minimized" : ""
      }`;
      container.innerHTML = this.getSelectorHTML();
      document.body.appendChild(container);

      // 绑定拖动事件 - 区分最小化和正常状态
      this.bindDragEvents(container);

      if (!this.isMinimized) {
        // 非最小化状态下绑定正常事件
        this.bindToggleEvents();
        this.bindSearchEvents();
        this.bindExpandAllEvent();
      }

      this.bindEvents();
    }

    // 获取选择器HTML
    getSelectorHTML() {
      const currentPathAccounts = this.getCurrentPathAccounts();
      const accountCount = Object.values(currentPathAccounts).reduce(
        (total, group) => {
          return total + (group && group.accounts ? group.accounts.length : 0);
        },
        0
      );

      // 最小化状态下的简化HTML - 圆形设计
      if (this.isMinimized) {
        return `
                    <div class="account-selector-header">
                        <div class="account-selector-title">
                            <i class="fas fa-user-circle" title="点击展开账号管理器"></i>
                        </div>
                    </div>
                `;
      }

      // 搜索状态下禁用展开/收起所有按钮
      const expandBtnDisabled = this.searchTerm ? "disabled" : "";
      const expandBtnTitle = this.searchTerm
        ? "搜索状态下无法使用"
        : this.allExpanded
        ? "收起所有"
        : "展开所有";

      return `
                <div class="account-selector-header">
                    <div class="account-selector-title">
                        <i class="fas fa-user-circle"></i>
                        账号管理器
                        <span style="font-size:12px;opacity:0.9;margin-left:8px">${accountCount}个账号</span>
                    </div>
                    <div class="header-controls">
                        <button class="expand-all-btn btn-outline btn-sm" id="expandAllBtn" title="${expandBtnTitle}" ${expandBtnDisabled}>
                            <i class="fas ${
                              this.allExpanded
                                ? "fa-folder-minus"
                                : "fa-folder-plus"
                            }"></i>
                        </button>
                        <div class="drag-handle" title="拖动"><i class="fas fa-grip-vertical"></i></div>
                        <button class="minimize-btn btn-outline btn-sm" id="minimizeBtn" title="最小化"><i class="fas fa-window-minimize"></i></button>
                    </div>
                </div>
                <div class="account-selector-body">
                    <div class="search-container">
                        <input type="text" class="search-input" id="accountSearch" placeholder="搜索账号..." value="${
                          this.searchTerm
                        }">
                        <div class="search-actions">
                            <button class="search-btn search" id="searchBtn" title="搜索"><i class="fas fa-search"></i></button>
                            ${
                              this.searchTerm
                                ? '<button class="search-btn clear" id="clearSearchBtn" title="清除搜索"><i class="fas fa-times"></i></button>'
                                : ""
                            }
                        </div>
                    </div>
                    ${this.renderAccountGroups(currentPathAccounts)}
                </div>
                <div class="action-buttons">
                    <button class="btn btn-primary" id="addAccountBtn"><i class="fas fa-plus-circle"></i>手动添加</button>
                    <button class="btn btn-secondary" id="quickAddBtn"><i class="fas fa-bolt"></i>快速添加</button>
                </div>
            `;
    }

    // 渲染账号分组 - 使用虚拟滚动优化性能
    renderAccountGroups(currentPathAccounts) {
      let html = "";
      let hasResults = false;
      const accountCount = Object.values(currentPathAccounts).reduce(
        (total, group) => {
          return total + (group && group.accounts ? group.accounts.length : 0);
        },
        0
      );

      if (accountCount === 0) {
        return `<div class="empty-state"><i class="fas fa-users"></i><p>暂无保存的账号<br>点击下方按钮手动添加</p></div>`;
      }

      Object.keys(currentPathAccounts).forEach((mainAccount) => {
        const accountGroup = this.getAccountGroup(mainAccount);
        if (!accountGroup || !accountGroup.accounts) return;

        const accounts = accountGroup.accounts;
        const remark = accountGroup.remark || "";
        const filteredAccounts = this.filterAccounts(
          accounts,
          mainAccount,
          remark
        );
        const displayAccounts = this.shouldUseVirtualScroll(filteredAccounts)
          ? this.getVirtualScrollItems(filteredAccounts)
          : filteredAccounts.slice(0, CONFIG.maxAccountsPerGroup);

        const hasMore = filteredAccounts.length > CONFIG.maxAccountsPerGroup;

        if (filteredAccounts.length > 0 || !this.searchTerm) {
          hasResults = true;
          const isExpanded = this.searchTerm ? true : this.allExpanded;

          html += `
                        <div class="account-selector-group">
                            <div class="account-group-header" data-main-account="${mainAccount}">
                                <div class="account-group-info">
                                    <div class="account-group-name">
                                        <i class="fas fa-folder"></i>
                                        ${this.highlightText(mainAccount)}
                                        <span class="account-count">${
                                          filteredAccounts.length
                                        }</span>
                                    </div>
                                    ${
                                      remark
                                        ? `<div class="account-group-remark">${this.highlightText(
                                            remark
                                          )}</div>`
                                        : ""
                                    }
                                </div>
                                <div class="account-group-actions">
                                    <div class="btn-group-compact">
                                        <button class="toggle-btn" title="${
                                          isExpanded ? "收起" : "展开"
                                        }"><i class="fas fa-chevron-${
            isExpanded ? "up" : "down"
          }"></i></button>
                                        <button class="btn btn-warning btn-sm btn-icon edit-main-account-btn" data-main-account="${mainAccount}" title="编辑主账号"><i class="fas fa-edit"></i></button>
                                        <button class="btn btn-danger btn-sm btn-icon delete-main-account-btn" data-main-account="${mainAccount}" title="删除主账号"><i class="fas fa-trash-alt"></i></button>
                                    </div>
                                </div>
                            </div>
                            <div class="account-list ${
                              isExpanded ? "expanded" : ""
                            }">
                    `;

          if (this.shouldUseVirtualScroll(filteredAccounts)) {
            html += this.renderVirtualScrollContainer(
              filteredAccounts,
              mainAccount,
              accounts
            );
          } else {
            displayAccounts.forEach((account) => {
              if (typeof account === "object" && account.username) {
                html += this.renderAccountItem(account, mainAccount, accounts);
              }
            });

            if (hasMore) {
              html += `<div style="padding:12px 20px 8px"><button class="show-more-btn" data-main-account="${mainAccount}"><i class="fas fa-chevron-down"></i>显示更多 (${
                filteredAccounts.length - CONFIG.maxAccountsPerGroup
              }个)</button></div>`;
            }
          }

          html += `</div></div>`;
        }
      });

      if (this.searchTerm && !hasResults) {
        html = `<div class="empty-state"><i class="fas fa-search"></i><p>没有找到匹配的账号<br>尝试使用其他关键词搜索</p></div>`;
      }

      return html;
    }

    // 判断是否应该使用虚拟滚动
    shouldUseVirtualScroll(accounts) {
      return accounts.length > 20; // 超过20个账号时启用虚拟滚动
    }

    // 渲染虚拟滚动容器
    renderVirtualScrollContainer(accounts, mainAccount, originalAccounts) {
      const totalHeight = accounts.length * CONFIG.virtualScroll.itemHeight;

      return `
                <div class="virtual-scroll-container" style="height: 400px; overflow-y: auto;"
                     onscroll="window.accountManager.handleVirtualScroll(this, '${mainAccount}')"
                     data-total-items="${accounts.length}">
                    <div class="virtual-scroll-content" style="height: ${totalHeight}px;">
                        ${this.renderVirtualScrollItems(
                          accounts,
                          mainAccount,
                          originalAccounts,
                          0
                        )}
                    </div>
                </div>
            `;
    }

    // 渲染虚拟滚动项目
    renderVirtualScrollItems(
      accounts,
      mainAccount,
      originalAccounts,
      startIndex = 0
    ) {
      let html = "";
      const visibleCount =
        Math.ceil(400 / CONFIG.virtualScroll.itemHeight) +
        CONFIG.virtualScroll.bufferSize;
      const endIndex = Math.min(startIndex + visibleCount, accounts.length);

      for (let i = startIndex; i < endIndex; i++) {
        const account = accounts[i];
        if (typeof account === "object" && account.username) {
          html += `
                        <div class="virtual-scroll-item" style="top: ${
                          i * CONFIG.virtualScroll.itemHeight
                        }px; height: ${CONFIG.virtualScroll.itemHeight}px;">
                            ${this.renderAccountItem(
                              account,
                              mainAccount,
                              originalAccounts
                            )}
                        </div>
                    `;
        }
      }

      return html;
    }

    // 获取虚拟滚动项目
    getVirtualScrollItems(accounts) {
      // 虚拟滚动模式下只返回可见区域的项目
      return accounts.slice(
        0,
        Math.ceil(400 / CONFIG.virtualScroll.itemHeight) +
          CONFIG.virtualScroll.bufferSize
      );
    }

    // 处理虚拟滚动
    handleVirtualScroll(container, mainAccount) {
      const scrollTop = container.scrollTop;
      const accounts = this.getFilteredAccounts(mainAccount);
      const startIndex = Math.floor(
        scrollTop / CONFIG.virtualScroll.itemHeight
      );

      const content = container.querySelector(".virtual-scroll-content");
      if (content) {
        content.innerHTML = this.renderVirtualScrollItems(
          accounts,
          mainAccount,
          this.getAccountGroup(mainAccount).accounts,
          startIndex
        );
      }
    }

    // 获取过滤后的账号
    getFilteredAccounts(mainAccount) {
      const accountGroup = this.getAccountGroup(mainAccount);
      if (!accountGroup) return [];

      const accounts = accountGroup.accounts || [];
      const remark = accountGroup.remark || "";
      return this.filterAccounts(accounts, mainAccount, remark);
    }

    // 渲染单个账号项目
    renderAccountItem(account, mainAccount, originalAccounts) {
      const addedDate = new Date(account.addedTime);
      const formattedTime = isNaN(addedDate.getTime())
        ? account.addedTime
        : `${addedDate.getFullYear()}-${(addedDate.getMonth() + 1)
            .toString()
            .padStart(2, "0")}-${addedDate
            .getDate()
            .toString()
            .padStart(2, "0")} ${addedDate
            .getHours()
            .toString()
            .padStart(2, "0")}:${addedDate
            .getMinutes()
            .toString()
            .padStart(2, "0")}:${addedDate
            .getSeconds()
            .toString()
            .padStart(2, "0")}`;

      return `
                <div class="account-item">
                    <div class="account-info">
                        <div class="account-username">${this.highlightText(
                          account.username
                        )}</div>
                        <div class="account-added">添加于 ${formattedTime}</div>
                    </div>
                    <div class="account-actions">
                        <button class="btn btn-success btn-sm account-login-btn" data-main-account="${mainAccount}" data-index="${this.getOriginalIndex(
        originalAccounts,
        account
      )}"><i class="fas fa-sign-in-alt"></i>登录</button>
                        <button class="btn btn-danger btn-sm btn-icon account-delete-btn" data-main-account="${mainAccount}" data-index="${this.getOriginalIndex(
        originalAccounts,
        account
      )}" title="删除账号"><i class="fas fa-trash"></i></button>
                    </div>
                </div>
            `;
    }

    // 过滤账号
    filterAccounts(accounts, mainAccount, remark) {
      if (!this.searchTerm) {
        return accounts.filter(
          (acc) => typeof acc === "object" && acc.username
        );
      }

      const searchTerm = this.searchTerm.toLowerCase();
      const mainAccountMatches = mainAccount.toLowerCase().includes(searchTerm);
      const remarkMatches = remark.toLowerCase().includes(searchTerm);

      if (mainAccountMatches || remarkMatches) {
        return accounts.filter(
          (acc) => typeof acc === "object" && acc.username
        );
      }

      return accounts.filter(
        (acc) =>
          typeof acc === "object" &&
          acc.username &&
          acc.username.toLowerCase().includes(searchTerm)
      );
    }

    // 高亮搜索文本
    highlightText(text) {
      if (!this.searchTerm || !text) return text;

      const searchTerm = this.searchTerm.toLowerCase();
      const textLower = text.toLowerCase();
      const index = textLower.indexOf(searchTerm);

      if (index === -1) return text;

      const before = text.substring(0, index);
      const match = text.substring(index, index + searchTerm.length);
      const after = text.substring(index + searchTerm.length);

      return `${before}<span class="search-highlight">${match}</span>${after}`;
    }

    // 获取账号在原始数组中的索引
    getOriginalIndex(accounts, account) {
      return accounts.findIndex(
        (acc) => typeof acc === "object" && acc.username === account.username
      );
    }

    // 绑定搜索事件
    bindSearchEvents() {
      const searchInput = document.getElementById("accountSearch");
      const searchBtn = document.getElementById("searchBtn");
      const clearSearchBtn = document.getElementById("clearSearchBtn");

      if (searchInput) {
        if (this.searchTimeout) {
          clearTimeout(this.searchTimeout);
          this.searchTimeout = null;
        }

        if (searchBtn) {
          searchBtn.addEventListener("click", () => this.performSearch());
        }

        if (clearSearchBtn) {
          clearSearchBtn.addEventListener("click", () => {
            searchInput.value = "";
            this.searchTerm = "";
            this.injectAccountSelector();
          });
        }

        searchInput.addEventListener("keypress", (e) => {
          if (e.key === "Enter") this.performSearch();
        });
      }
    }

    // 执行搜索
    performSearch() {
      const searchInput = document.getElementById("accountSearch");
      if (searchInput) {
        this.searchTerm = searchInput.value.trim();
        this.injectAccountSelector();
      }
    }

    // 绑定拖动事件 - 修复最小化状态下的拖动和点击区分
    bindDragEvents(container) {
      const header = container.querySelector(".account-selector-header");

      header.addEventListener("mousedown", (e) => {
        // 如果点击的是按钮或图标，不触发拖动
        if (
          e.target.closest("button") ||
          (this.isMinimized && e.target.closest(".account-selector-title i"))
        ) {
          return;
        }

        this.isDragging = true;
        const rect = container.getBoundingClientRect();
        this.dragOffset.x = e.clientX - rect.left;
        this.dragOffset.y = e.clientY - rect.top;
        this.dragStartPos.x = e.clientX;
        this.dragStartPos.y = e.clientY;
        this.lastClickTime = Date.now();
        container.style.transition = "none";
        document.body.style.userSelect = "none";
        e.preventDefault();
      });

      document.addEventListener("mousemove", (e) => {
        if (!this.isDragging) return;

        const x = e.clientX - this.dragOffset.x;
        const y = e.clientY - this.dragOffset.y;
        const maxX = window.innerWidth - container.offsetWidth;
        const maxY = window.innerHeight - container.offsetHeight;

        container.style.left = Math.max(0, Math.min(x, maxX)) + "px";
        container.style.top = Math.max(0, Math.min(y, maxY)) + "px";
      });

      document.addEventListener("mouseup", (e) => {
        if (this.isDragging) {
          this.isDragging = false;
          container.style.transition = "all 0.3s cubic-bezier(0.4, 0, 0.2, 1)";
          document.body.style.userSelect = "";

          // 判断是否是点击而不是拖动
          const dragDistance = Math.sqrt(
            Math.pow(e.clientX - this.dragStartPos.x, 2) +
              Math.pow(e.clientY - this.dragStartPos.y, 2)
          );

          const clickDuration = Date.now() - this.lastClickTime;

          // 如果是最小化状态，且移动距离很小，时间很短，则认为是点击
          if (
            this.isMinimized &&
            dragDistance < this.dragThreshold &&
            clickDuration < this.clickThreshold
          ) {
            this.toggleMinimize();
          }
        }
      });
    }

    // 绑定事件
    bindEvents() {
      document.addEventListener("click", (e) => {
        // 登录按钮
        if (e.target.closest(".account-login-btn")) {
          const button = e.target.closest(".account-login-btn");
          this.fillAndLogin(
            button.dataset.mainAccount,
            parseInt(button.dataset.index)
          );
        }
        // 删除按钮
        else if (e.target.closest(".account-delete-btn")) {
          const button = e.target.closest(".account-delete-btn");
          this.deleteAccount(
            button.dataset.mainAccount,
            parseInt(button.dataset.index)
          );
        }
        // 编辑主账号
        else if (e.target.closest(".edit-main-account-btn")) {
          const button = e.target.closest(".edit-main-account-btn");
          this.editMainAccount(button.dataset.mainAccount);
        }
        // 删除主账号
        else if (e.target.closest(".delete-main-account-btn")) {
          const button = e.target.closest(".delete-main-account-btn");
          this.deleteMainAccount(button.dataset.mainAccount);
        }
        // 手动添加
        else if (e.target.closest("#addAccountBtn")) {
          this.showManualAddForm();
        }
        // 快速添加
        else if (e.target.closest("#quickAddBtn")) {
          this.quickAddCurrentAccount();
        }
        // 最小化
        else if (!this.isMinimized && e.target.closest("#minimizeBtn")) {
          this.toggleMinimize();
        }
        // 显示更多
        else if (e.target.closest(".show-more-btn")) {
          const button = e.target.closest(".show-more-btn");
          this.showAllAccounts(button.dataset.mainAccount);
        }
        // 最小化状态下的图标点击
        else if (
          this.isMinimized &&
          e.target.closest(".account-selector-title i")
        ) {
          // 这里不处理，因为已经在拖动事件中处理了
        }
      });
    }

    // 单独绑定展开所有事件
    bindExpandAllEvent() {
      const expandBtn = document.getElementById("expandAllBtn");
      if (expandBtn) {
        const newButton = expandBtn.cloneNode(true);
        expandBtn.parentNode.replaceChild(newButton, expandBtn);
        newButton.addEventListener("click", (e) => {
          e.stopPropagation();
          this.toggleExpandAll();
        });
      }
    }

    // 切换全局展开/收起状态
    toggleExpandAll() {
      if (this.searchTerm) {
        this.showMessage("搜索状态下无法使用展开/收起所有功能", "warning");
        return;
      }

      this.allExpanded = !this.allExpanded;
      this.injectAccountSelector();
    }

    // 显示所有账号
    showAllAccounts(mainAccount) {
      const accountGroup = this.getAccountGroup(mainAccount);
      if (!accountGroup) return;

      const accounts = accountGroup.accounts || [];
      const remark = accountGroup.remark || "";
      const filteredAccounts = this.filterAccounts(
        accounts,
        mainAccount,
        remark
      );

      Swal.fire({
        title: `${mainAccount} - 所有账号`,
        html: `
                    <div class="account-manager-form">
                        <div style="max-height:400px;overflow-y:auto">
                            ${filteredAccounts
                              .map((account) => {
                                if (
                                  typeof account === "object" &&
                                  account.username
                                ) {
                                  const addedDate = new Date(account.addedTime);
                                  const formattedTime = `${addedDate.getFullYear()}-${(
                                    addedDate.getMonth() + 1
                                  )
                                    .toString()
                                    .padStart(2, "0")}-${addedDate
                                    .getDate()
                                    .toString()
                                    .padStart(2, "0")} ${addedDate
                                    .getHours()
                                    .toString()
                                    .padStart(2, "0")}:${addedDate
                                    .getMinutes()
                                    .toString()
                                    .padStart(2, "0")}:${addedDate
                                    .getSeconds()
                                    .toString()
                                    .padStart(2, "0")}`;

                                  return `
                                        <div class="account-item" style="margin-bottom:12px;border:1px solid rgba(0,0,0,0.1);border-radius:8px">
                                            <div class="account-info">
                                                <div class="account-username">${this.highlightText(
                                                  account.username
                                                )}</div>
                                                <div class="account-added">添加于 ${formattedTime}</div>
                                            </div>
                                            <div class="account-actions">
                                                <button class="btn btn-success btn-sm quick-login-btn" data-main-account="${mainAccount}" data-index="${this.getOriginalIndex(
                                    accounts,
                                    account
                                  )}"><i class="fas fa-sign-in-alt"></i>登录</button>
                                            </div>
                                        </div>
                                    `;
                                }
                                return "";
                              })
                              .join("")}
                        </div>
                    </div>
                `,
        showConfirmButton: false,
        showCloseButton: true,
        width: 500,
        customClass: {
          popup: "account-manager-dialog",
          closeButton: "account-manager-close",
        },
        didOpen: () => {
          document.querySelectorAll(".quick-login-btn").forEach((button) => {
            button.addEventListener("click", () => {
              this.fillAndLogin(
                button.dataset.mainAccount,
                parseInt(button.dataset.index)
              );
              Swal.close();
            });
          });
        },
      });
    }

    // 切换最小化状态
    toggleMinimize() {
      this.isMinimized = !this.isMinimized;
      GM_setValue(CONFIG.minimizedKey, this.isMinimized);
      this.injectAccountSelector();
    }

    // 绑定折叠展开事件
    bindToggleEvents() {
      document.querySelectorAll(".account-group-header").forEach((header) => {
        header.addEventListener("click", (e) => {
          if (e.target.closest(".btn-group-compact")) return;
          const list = header.nextElementSibling;
          const toggleBtn = header.querySelector(".toggle-btn i");
          list.classList.toggle("expanded");
          toggleBtn.className = list.classList.contains("expanded")
            ? "fas fa-chevron-up"
            : "fas fa-chevron-down";
        });

        const toggleBtn = header.querySelector(".toggle-btn");
        toggleBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          const list = header.nextElementSibling;
          const icon = toggleBtn.querySelector("i");
          list.classList.toggle("expanded");
          icon.className = list.classList.contains("expanded")
            ? "fas fa-chevron-up"
            : "fas fa-chevron-down";
        });
      });
    }

    // 编辑主账号信息
    editMainAccount(mainAccount) {
      const accountGroup = this.getAccountGroup(mainAccount);
      if (!accountGroup) return;

      const currentRemark = accountGroup.remark || "";

      Swal.fire({
        title: "编辑主账号信息",
        html: `
                    <div class="account-manager-form">
                        <div class="form-group">
                            <label class="form-label">主账号</label>
                            <input type="text" class="form-input" id="edit-mainAccount" value="${mainAccount}" readonly>
                        </div>
                        <div class="form-group">
                            <label class="form-label">备注信息</label>
                            <textarea class="form-textarea" id="edit-remark" placeholder="请输入主账号备注信息">${currentRemark}</textarea>
                        </div>
                        <div class="form-actions">
                            <button type="button" class="btn btn-secondary" id="cancelEditMainAccount"><i class="fas fa-times"></i>取消</button>
                            <button type="button" class="btn btn-primary" id="confirmEditMainAccount"><i class="fas fa-check"></i>保存</button>
                        </div>
                    </div>
                `,
        showConfirmButton: false,
        showCloseButton: true,
        width: 450,
        customClass: {
          popup: "account-manager-dialog",
          closeButton: "account-manager-close",
        },
        didOpen: () => {
          document
            .getElementById("confirmEditMainAccount")
            .addEventListener("click", () =>
              this.confirmEditMainAccount(mainAccount)
            );
          document
            .getElementById("cancelEditMainAccount")
            .addEventListener("click", () => Swal.close());
        },
      });
    }

    // 确认编辑主账号信息
    confirmEditMainAccount(mainAccount) {
      const accountGroup = this.getAccountGroup(mainAccount);
      if (!accountGroup) return;

      const remark = document.getElementById("edit-remark").value.trim();
      accountGroup.remark = remark;

      this.saveAccounts();
      this.injectAccountSelector();
      this.showMessage("主账号信息已更新", "success");
      Swal.close();
    }

    // 删除主账号
    deleteMainAccount(mainAccount) {
      const accountGroup = this.getAccountGroup(mainAccount);
      if (!accountGroup) return;

      const accountCount = accountGroup.accounts
        ? accountGroup.accounts.length
        : 0;

      this.showConfirmDialog(
        `确定要删除主账号 "${mainAccount}" 吗？这将删除该主账号下的 ${accountCount} 个账号，此操作不可撤销！`,
        () => {
          const currentPathAccounts = this.getCurrentPathAccounts();
          delete currentPathAccounts[mainAccount];
          this.saveAccounts();
          this.injectAccountSelector();
          this.showMessage(
            `主账号 "${mainAccount}" 及其 ${accountCount} 个账号已删除`,
            "success"
          );
        }
      );
    }

    // 显示手动添加表单
    showManualAddForm() {
      const mainAccountList = this.getMainAccountList();
      const mainAccountOptions = mainAccountList
        .map(
          (accountInfo) =>
            `<option value="${accountInfo.mainAccount}">${accountInfo.mainAccount}</option>`
        )
        .join("");

      Swal.fire({
        title: "手动添加账号",
        html: `
                    <div class="account-manager-form">
                        <div class="default-password-section">
                            <h4>默认密码设置</h4>
                            <div class="password-input-container">
                                <input type="password" class="form-input" id="default-password" placeholder="设置默认密码" value="${this.defaultPassword}">
                                <button type="button" class="password-toggle" id="toggleDefaultPassword"><i class="fas fa-eye"></i></button>
                            </div>
                            <div class="default-password-actions">
                                <button type="button" class="btn btn-success" id="setDefaultPassword"><i class="fas fa-save"></i>保存</button>
                                <button type="button" class="btn btn-danger" id="clearDefaultPassword"><i class="fas fa-trash"></i>清除</button>
                            </div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">主账号</label>
                            <div class="main-account-input-group">
                                <select class="main-account-select" id="manual-mainAccount"><option value="">-- 选择现有主账号 --</option>${mainAccountOptions}</select>
                                <span class="main-account-or">或</span>
                                <input type="text" class="form-input" id="manual-mainAccount-new" placeholder="输入新主账号">
                            </div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">主账号备注</label>
                            <textarea class="form-textarea" id="manual-remark" placeholder="请输入主账号备注信息（可选）"></textarea>
                        </div>
                        <div class="form-group">
                            <label class="form-label">用户名</label>
                            <input type="text" class="form-input" id="manual-username" placeholder="请输入用户名">
                        </div>
                        <div class="form-group">
                            <label class="form-label">密码</label>
                            <div class="password-input-container">
                                <input type="password" class="form-input" id="manual-password" placeholder="请输入密码" value="${this.defaultPassword}">
                                <button type="button" class="password-toggle" id="togglePassword"><i class="fas fa-eye"></i></button>
                            </div>
                        </div>
                        <div class="form-actions">
                            <button type="button" class="btn btn-secondary" id="cancelManualAdd"><i class="fas fa-times"></i>取消</button>
                            <button type="button" class="btn btn-primary" id="confirmManualAdd"><i class="fas fa-check"></i>保存</button>
                        </div>
                    </div>
                `,
        showConfirmButton: false,
        showCloseButton: true,
        width: 500,
        customClass: {
          popup: "account-manager-dialog",
          closeButton: "account-manager-close",
        },
        didOpen: () => {
          document
            .getElementById("confirmManualAdd")
            .addEventListener("click", () => this.confirmManualAdd());
          document
            .getElementById("cancelManualAdd")
            .addEventListener("click", () => Swal.close());

          const mainAccountSelect =
            document.getElementById("manual-mainAccount");
          const newMainAccountInput = document.getElementById(
            "manual-mainAccount-new"
          );

          mainAccountSelect.addEventListener("change", (e) => {
            if (e.target.value) {
              newMainAccountInput.value = "";
              const selectedMainAccount = e.target.value;
              const accountGroup = this.getAccountGroup(selectedMainAccount);
              const remark = accountGroup ? accountGroup.remark : "";
              document.getElementById("manual-remark").value = remark;
            }
          });

          newMainAccountInput.addEventListener("input", (e) => {
            if (e.target.value.trim()) {
              mainAccountSelect.value = "";
              document.getElementById("manual-remark").value = "";
            }
          });

          document
            .getElementById("setDefaultPassword")
            .addEventListener("click", () => {
              const defaultPassword =
                document.getElementById("default-password").value;
              this.setDefaultPassword(defaultPassword);
            });

          document
            .getElementById("clearDefaultPassword")
            .addEventListener("click", () => this.clearDefaultPassword());

          document
            .getElementById("togglePassword")
            .addEventListener("click", (e) => {
              const passwordInput = document.getElementById("manual-password");
              const toggleIcon = e.target.closest("button").querySelector("i");
              if (passwordInput.type === "password") {
                passwordInput.type = "text";
                toggleIcon.className = "fas fa-eye-slash";
              } else {
                passwordInput.type = "password";
                toggleIcon.className = "fas fa-eye";
              }
            });

          document
            .getElementById("toggleDefaultPassword")
            .addEventListener("click", (e) => {
              const passwordInput = document.getElementById("default-password");
              const toggleIcon = e.target.closest("button").querySelector("i");
              if (passwordInput.type === "password") {
                passwordInput.type = "text";
                toggleIcon.className = "fas fa-eye-slash";
              } else {
                passwordInput.type = "password";
                toggleIcon.className = "fas fa-eye";
              }
            });

          const inputs = document.querySelectorAll(
            ".form-input, .form-textarea, .main-account-select"
          );
          inputs.forEach((input) => {
            input.addEventListener("keypress", (e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                this.confirmManualAdd();
              }
            });
          });
        },
      });
    }

    // 设置默认密码
    setDefaultPassword(password) {
      this.defaultPassword = password;
      GM_setValue(CONFIG.defaultPasswordKey, password);

      const passwordInput = document.getElementById("manual-password");
      if (passwordInput) passwordInput.value = password;

      this.showMessage("默认密码已设置", "success");
    }

    // 清除默认密码
    clearDefaultPassword() {
      this.defaultPassword = "";
      GM_setValue(CONFIG.defaultPasswordKey, "");

      const passwordInput = document.getElementById("manual-password");
      if (passwordInput) passwordInput.value = "";

      this.showMessage("默认密码已清除", "success");
    }

    // 确认手动添加
    confirmManualAdd() {
      const mainAccountSelect = document.getElementById("manual-mainAccount");
      const newMainAccountInput = document.getElementById(
        "manual-mainAccount-new"
      );

      let mainAccount =
        newMainAccountInput.value.trim() || mainAccountSelect.value;

      const remark = document.getElementById("manual-remark").value.trim();
      const username = document.getElementById("manual-username").value.trim();
      const password = document.getElementById("manual-password").value;

      if (!mainAccount || !username || !password) {
        this.showMessage("请填写主账号、用户名和密码", "error");
        return;
      }

      this.addAccount(mainAccount, username, password, remark);
      Swal.close();
    }

    // 快速添加当前账号
    quickAddCurrentAccount() {
      const mainAccountInput = document.querySelector(
        'input[placeholder*="主账号"]'
      );
      const usernameInput = document.querySelector(
        'input[placeholder*="用户名"]'
      );
      const passwordInput = document.querySelector('input[type="password"]');

      if (!mainAccountInput || !usernameInput || !passwordInput) {
        this.showMessage("请先填写登录信息", "error");
        return;
      }

      const mainAccount = mainAccountInput.value.trim();
      const username = usernameInput.value.trim();
      const password = passwordInput.value;

      if (!mainAccount || !username || !password) {
        this.showMessage("请填写完整的主账号、用户名和密码", "error");
        return;
      }

      this.addAccount(mainAccount, username, password);
    }

    // 添加账号
    addAccount(mainAccount, username, password, remark = "") {
      const currentPathAccounts = this.getCurrentPathAccounts();
      let accountGroup = this.getAccountGroup(mainAccount);

      if (!accountGroup) {
        currentPathAccounts[mainAccount] = { accounts: [], remark: remark };
        accountGroup = currentPathAccounts[mainAccount];
      } else if (remark && accountGroup.remark !== remark) {
        accountGroup.remark = remark;
      }

      const existingIndex = accountGroup.accounts.findIndex(
        (acc) => typeof acc === "object" && acc.username === username
      );

      if (existingIndex >= 0) {
        accountGroup.accounts[existingIndex].password = password;
        this.showMessage("账号密码已更新", "success");
      } else {
        accountGroup.accounts.push({
          username: username,
          password: password,
          addedTime: new Date().toISOString(),
        });
        this.showMessage("账号已保存", "success");
      }

      this.saveAccounts();
      this.injectAccountSelector();
    }

    // 填充表单并登录
    fillAndLogin(mainAccount, index) {
      const accountGroup = this.getAccountGroup(mainAccount);
      if (!accountGroup) return;

      const account = accountGroup.accounts[index];

      const mainAccountInput = document.querySelector(
        'input[placeholder*="主账号"]'
      );
      if (mainAccountInput) {
        mainAccountInput.value = mainAccount;
        mainAccountInput.dispatchEvent(new Event("input", { bubbles: true }));
      }

      const usernameInput =
        document.querySelector('input[placeholder*="用户名"]') ||
        document.querySelector('input[placeholder*="登录账号"]');
      if (usernameInput) {
        usernameInput.value = account.username;
        usernameInput.dispatchEvent(new Event("input", { bubbles: true }));
      }

      const passwordInput = document.querySelector('input[type="password"]');
      if (passwordInput) {
        passwordInput.value = account.password;
        passwordInput.dispatchEvent(new Event("input", { bubbles: true }));
      }

      const rememberCheckbox = document.querySelector('input[type="checkbox"]');
      if (rememberCheckbox && !rememberCheckbox.checked) {
        rememberCheckbox.click();
      }

      setTimeout(() => {
        const loginButton =
          document.querySelector(
            ".el-button.login-btn:not(.account-selector-btn)"
          ) || document.querySelector(".login-form .el-button");
        if (loginButton) loginButton.click();
      }, CONFIG.autoLoginDelay);

      this.showMessage("正在自动登录...", "success");
    }

    // 删除账号
    deleteAccount(mainAccount, index) {
      const accountGroup = this.getAccountGroup(mainAccount);
      if (!accountGroup) return;

      if (accountGroup.accounts && accountGroup.accounts[index]) {
        accountGroup.accounts.splice(index, 1);

        if (accountGroup.accounts.length === 0) {
          const currentPathAccounts = this.getCurrentPathAccounts();
          delete currentPathAccounts[mainAccount];
        }

        this.saveAccounts();
        this.injectAccountSelector();
        this.showMessage("账号已删除", "success");
      }
    }

    // 显示消息
    showMessage(message, type = "info") {
      if (typeof Swal !== "undefined") {
        const Toast = Swal.mixin({
          toast: true,
          position: "top-end",
          showConfirmButton: false,
          timer: 3000,
          timerProgressBar: true,
          didOpen: (toast) => {
            toast.addEventListener("mouseenter", Swal.stopTimer);
            toast.addEventListener("mouseleave", Swal.resumeTimer);
          },
        });

        Toast.fire({
          icon: type,
          title: message,
          background:
            type === "error"
              ? "#fed7d7"
              : type === "success"
              ? "#c6f6d5"
              : type === "warning"
              ? "#feebc8"
              : "#e2e8f0",
          color:
            type === "error"
              ? "#c53030"
              : type === "success"
              ? "#276749"
              : type === "warning"
              ? "#d69e2e"
              : "#2d3748",
        });
      } else {
        alert(message);
      }
    }

    // 注册菜单命令
    registerMenuCommands() {
      GM_registerMenuCommand("🧹 清理当前路径账号", () => {
        this.showConfirmDialog(
          "确定要删除当前路径所有保存的账号吗？此操作不可撤销！",
          () => {
            this.accounts[this.currentFullPath] = {};
            this.saveAccounts();
            this.injectAccountSelector();
            this.showMessage("当前路径所有账号已清理", "success");
          }
        );
      });

      GM_registerMenuCommand("🗑️ 清理所有路径账号", () => {
        this.showConfirmDialog(
          "确定要删除所有路径保存的账号吗？此操作不可撤销！",
          () => {
            this.accounts = {};
            this.saveAccounts();
            this.injectAccountSelector();
            this.showMessage("所有路径账号已清理", "success");
          }
        );
      });

      GM_registerMenuCommand("📤 导出账号数据", () => {
        const dataStr = JSON.stringify(this.accounts, null, 2);
        const blob = new Blob([dataStr], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `account-backup-${
          new Date().toISOString().split("T")[0]
        }.json`;
        a.click();
        URL.revokeObjectURL(url);
        this.showMessage("账号数据已导出", "success");
      });

      GM_registerMenuCommand("📥 导入账号数据", () => {
        const input = document.createElement("input");
        input.type = "file";
        input.accept = ".json";
        input.onchange = (e) => {
          const file = e.target.files[0];
          if (!file) return;

          const reader = new FileReader();
          reader.onload = (event) => {
            try {
              const importedData = JSON.parse(event.target.result);
              this.accounts = importedData;
              this.saveAccounts();
              this.injectAccountSelector();
              this.showMessage("账号数据导入成功", "success");
            } catch (error) {
              this.showMessage("文件格式错误，请选择有效的JSON文件", "error");
            }
          };
          reader.readAsText(file);
        };
        input.click();
      });
    }

    // 显示确认对话框
    showConfirmDialog(message, confirmCallback) {
      if (typeof Swal !== "undefined") {
        Swal.fire({
          title: "确认操作",
          text: message,
          icon: "warning",
          showCancelButton: true,
          confirmButtonColor: "#e53e3e",
          cancelButtonColor: "#718096",
          confirmButtonText: "确定",
          cancelButtonText: "取消",
          background: "#fff",
          color: "#2d3748",
          customClass: { popup: "account-manager-dialog" },
        }).then((result) => {
          if (result.isConfirmed) confirmCallback();
        });
      } else if (confirm(message)) {
        confirmCallback();
      }
    }
  }

  // 初始化账号管理器
  window.accountManager = new AccountManager();
})();
