

# AWS EC2 Start/Stop Automation

AWS Lambda と Amazon EventBridge Scheduler を用いて、EC2 インスタンスの起動・停止を自動化する学習用プロジェクトです。

## 概要

このプロジェクトでは、以下の 2 つの Lambda 関数を作成しています。

- `stop_ec2`: 指定した EC2 インスタンスを停止する
- `start_ec2`: 指定した EC2 インスタンスを起動する

これらを EventBridge Scheduler と組み合わせることで、たとえば以下のような運用ができます。

- 毎日 08:00 に EC2 を起動
- 毎日 22:00 に EC2 を停止

常時起動が不要な環境では、EC2 の稼働時間を抑えることでコスト最適化につながります。

## 使用技術

- AWS Lambda
- Amazon EC2
- Amazon EventBridge Scheduler
- IAM
- Python (`boto3`)

## ディレクトリ構成

```text
lambda_code/
├── README.md
├── stop_ec2/
│   ├── lambda_function.py
│   ├── README.md
│   └── test_event.json
└── start_ec2/
    ├── lambda_function.py
    ├── README.md
    └── test_event.json
```

## 構成

### stop_ec2
EC2 インスタンスを停止する Lambda 関数です。

### start_ec2
EC2 インスタンスを起動する Lambda 関数です。

## 実装内容

### 1. Lambda 関数の作成
- Python で Lambda 関数を作成
- `boto3` を使って EC2 の起動・停止 API を実行
- 環境変数で `INSTANCE_ID` と `EC2_REGION` を管理

### 2. 環境変数対応
コードにインスタンス ID を直接書かず、Lambda の環境変数から取得するように実装しています。

使用する環境変数:

- `INSTANCE_ID`
- `EC2_REGION`

### 3. IAM ロールの最小権限化
用途ごとに必要な権限を見直し、不要な権限を削減しました。

例:

- 停止用 Lambda: `ec2:StopInstances`, `ec2:DescribeInstances`
- 起動用 Lambda: `ec2:StartInstances`, `ec2:DescribeInstances`

### 4. EventBridge Scheduler の設定
Lambda 関数を定期実行するため、EventBridge Scheduler を設定しました。

設定例:

- `stop-ec2-daily`: 毎日 22:00 に停止
- `start-ec2-daily`: 毎日 08:00 に起動
- Time zone: `Asia/Tokyo`
- Flexible time window: `Off`

## テスト
Lambda コンソールのテストイベントを利用して動作確認を行いました。

テストイベント例:

```json
{}
```

確認できたこと:

- EC2 の停止テスト成功
- EC2 の起動テスト成功
- EventBridge Scheduler の作成完了

## 学んだこと

- Lambda の Python ランタイムと Handler 設定の関係
- 環境変数を使った設定値の外出し
- IAM ロールを最小権限に近づける考え方
- EventBridge Scheduler を用いた定期実行の設定
- EC2 停止時と EBS 課金の関係

## 工夫した点

- インスタンス ID をコードにハードコードせず、環境変数化したこと
- 起動用と停止用で処理を分け、責務を明確にしたこと
- IAM 権限を見直し、必要最低限に近づけたこと
- README を分割し、各 Lambda の役割を整理したこと

## 今後の改善案

- 起動・停止を 1 つの Lambda に統合し、イベント内容で分岐する
- タグベースで対象インスタンスを切り替えられるようにする
- CloudWatch Logs を活用して監視を強化する
- Terraform や AWS SAM で IaC 化する
- 複数インスタンス対応に拡張する

## 実行イメージ

1. EventBridge Scheduler が指定時刻に実行される
2. Scheduler が Lambda を呼び出す
3. Lambda が EC2 API を呼び出す
4. EC2 が起動または停止する

## 補足

EC2 を停止しても、EBS ボリュームやスナップショットなどの保存系コストは継続する場合があります。
そのため、EC2 の停止は主に「インスタンス稼働時間の削減」に有効です。

## ライセンス

学習用の個人プロジェクトです。