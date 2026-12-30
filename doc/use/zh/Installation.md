<p align="center">
  <img src="../../pic/5.png"
       width="150"
       height="150"
       alt="logo">
</p>

# 在新電腦上安裝 Eng-Track

先準備 Git 和 Python。Git 可以幫你下載 Eng-Track，之後也能用一行指令更新。Python 負責執行程式。

## 1. 開啟終端機，準備 Git 和 Python

選擇你的作業系統。Eng-Track 已在 Chromebook 的 Linux 環境使用 Python 3.11 實測。

### Windows

開啟 **PowerShell**，確認電腦上是否已有 Git 和 Python：

```powershell
git --version
py -3 --version
```

如果兩行都顯示版本號，可以直接前往第 2 步。缺少哪一項，就執行對應的安裝指令。

安裝 Git：

```powershell
winget install --id Git.Git --exact
```

安裝 Python 3.11：

```powershell
winget install --id Python.Python.3.11 --exact
```

安裝完成後，關閉並重新開啟 PowerShell，再確認一次版本號。

### macOS

開啟「終端機」，確認 Git 和 Python 版本：

```bash
git --version
python3 --version
```

如果已有 Git 和 Python 3.11 或更新版本，可以直接前往第 2 步。

如果缺少 Git，執行以下指令，依系統提示完成安裝：

```bash
xcode-select --install
```

如果需要安裝或更新 Python，可以使用 Homebrew。先確認電腦上是否已有 `brew`：

```bash
brew --version
```

如果找不到 `brew`，先執行 Homebrew 官方安裝指令，再依終端機最後顯示的 `Next steps` 完成設定：

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

接著安裝 Python：

```bash
brew install python
python3 --version
```

### Chromebook、Debian 或 Ubuntu

Chromebook 第一次使用 Linux 時，先在系統設定中啟用「Linux 開發環境」，然後開啟 Linux 終端機。Debian 或 Ubuntu 使用者可直接開啟終端機。

```bash
git --version
python3 --version
```

如果缺少 Git 或 Python，執行：

```bash
sudo apt update
sudo apt install git python3
```

## 2. 下載 Eng-Track

以下指令適用於上述所有系統。第一行會回到你的個人資料夾，第二行會在裡面建立 `Eng-Track` 資料夾。

```bash
cd ~
git clone https://github.com/noa-jou/Eng-Track.git
cd Eng-Track
```

`git clone` 只需執行一次。

## 3. 啟動 Eng-Track

**Windows**

```powershell
py -3 eng-start.py
```

**macOS、Chromebook、Debian 或 Ubuntu**

```bash
python3 eng-start.py
```

看到 `Eng-Track` 主選單，就表示程式已啟動。手動建立字卡和拼字小考都可以離線使用。想用 Google 翻譯建卡時，再到「設定」加入自己的 API 金鑰。

## 下次使用

重新開啟終端機後，先回到專案資料夾：

```bash
cd ~/Eng-Track
```

然後執行第 3 步中適用於你系統的啟動指令。

## 更新 Eng-Track

更新前請先關閉 Eng-Track，並[備份資料庫](UserGuide.md#保留完整學習紀錄)。

新版首次開啟 v3 資料庫時，會自動升級至 v4，並移除已刪字卡的歷次答題紀錄。

在專案資料夾執行以下指令。

```bash
git pull --ff-only
```


---

[返回 Eng-Track 使用手冊](UserGuide.md)