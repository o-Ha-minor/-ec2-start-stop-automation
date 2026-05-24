# Start_EC2 Lambda

AWS Lambda から Amazon EC2 インスタンスを起動するシンプルな Python 関数です。
朝の自動起動などの自動化を想定しています。

## 概要

この Lambda 関数は、環境変数で指定した EC2 インスタンス ID に対して `start_instances` を実行します。

## 使用技術

- AWS Lambda
- Python
- boto3
- Amazon EventBridge（スケジュール実行する場合）

## ファイル構成

```text
lambda_code/
├── lambda_function.py
└── README.md
```

## コード概要

`lambda_function.py` は以下の環境変数を参照します。

- `INSTANCE_ID`: 停止対象の EC2 インスタンス ID
- `EC2_REGION`: AWS リージョン

`EC2_REGION` は未設定時に `ap-northeast-1` を使います。

## サンプルコード

```python
import json
import os

import boto3

EC2_REGION = os.environ.get("EC2_REGION", "ap-northeast-1")
INSTANCE_ID = os.environ.get("INSTANCE_ID")

ec2_client = boto3.client("ec2", region_name=EC2_REGION)


def lambda_handler(event, context):
    if not INSTANCE_ID:
        return {
            "statusCode": 500,
            "body": json.dumps(
                {"error": "Environment variable INSTANCE_ID is not set."}
            ),
        }

    try:
        response = ec2_client.start_instances(InstanceIds=[INSTANCE_ID])
        return {
            "statusCode": 200,
            "body": json.dumps(
                {
                    "message": "EC2 start initiated",
                    "response": response,
                },
                default=str,
            ),
        }
    except Exception as error:
        print(f"Error starting instance: {error}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(error)}),
        }
```

## Lambda の設定

### 1. ランタイム

AWS Lambda コンソールで以下のように設定します。

- Runtime: `Python 3.x`
- Handler: `lambda_function.lambda_handler`

> 現在 `Node.js 24.x` と `index.handler` になっている場合、このままでは Python コードは動作しません。Python ランタイムに変更してください。

### 2. 環境変数

設定する環境変数:

- `INSTANCE_ID=i-xxxxxxxxxxxxxxxxx`
- `EC2_REGION=ap-northeast-1`

### 3. 実行ロールの権限

最低限、Lambda 実行ロールに以下の権限が必要です。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:StartInstances",
        "ec2:DescribeInstances"
      ],
      "Resource": "*"
    }
  ]
}
```

## デプロイ方法

### AWS コンソールに直接貼り付ける場合

1. Lambda 関数を開く
2. ランタイムを Python に変更する
3. `lambda_function.py` の内容を貼り付ける
4. Handler を `lambda_function.lambda_handler` に変更する
5. 環境変数を設定する
6. テスト実行する

## テストイベント例

```json
{}
```

## EventBridge で定期起動する例

毎日 08:00 に実行する場合の cron 例:

```text
cron(0 23 * * ? *)
```

※ EventBridge Scheduler / EventBridge Rule の cron は UTC 基準です。日本時間 08:00 は UTC 23:00（前日）です。

## ローカル開発メモ

Lambda の Python ランタイムには boto3 が含まれていますが、ローカルで補完やテストをしたい場合はインストールしても構いません。

```bash
pip install boto3
```

仮想環境を使う場合:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install boto3
```

## 注意事項

- EC2 の起動そのものにより、インスタンス利用料が発生します。
- Public IP や Elastic IP の扱いによっては別途コストが発生することがあります。
- 本番環境では停止対象をタグで制御する設計も検討できます。

## 今後の改善案

- 環境変数ではなくタグベースで停止対象を判定する
- Stop 用 Lambda と組み合わせて自動起動・自動停止を構成する
- EventBridge と組み合わせて平日夜間・週末停止を自動化する
- CloudWatch Logs を使って停止結果を確認する