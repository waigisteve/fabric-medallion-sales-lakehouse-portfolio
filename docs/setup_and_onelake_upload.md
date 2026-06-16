# Setup and OneLake Upload Notes

## Fabric Setup

- Created Fabric workspace: `dp700-lab`
- Created Lakehouse: `lh_dp700` / `Sales`
- Created Bronze folder under: `Files/bronze`

## Dataset

Source dataset: Microsoft Learning sample sales order data.

Expected files:

```text
2019.csv
2020.csv
2021.csv
```

## WSL + AzCopy Upload Pattern

```bash
mkdir -p ~/dp700-data
cd ~/dp700-data
curl -L -o orders.zip https://raw.githubusercontent.com/MicrosoftLearning/dp-data/main/orders.zip
unzip orders.zip -d orders
```

Install AzCopy:

```bash
cd /tmp
wget -O azcopy.tar.gz https://aka.ms/downloadazcopy-v10-linux
tar -xvf azcopy.tar.gz
sudo cp ./azcopy_linux_amd64_*/azcopy /usr/local/bin/
azcopy --version
```

Login:

```bash
az login --tenant <TENANT_ID> --use-device-code
azcopy login --tenant-id "<TENANT_ID>"
```

Upload to OneLake:

```bash
azcopy copy "./orders/*" \
"https://onelake.dfs.fabric.microsoft.com/<WORKSPACE_ID>/<LAKEHOUSE_ID>/Files/bronze/" \
--recursive=true \
--trusted-microsoft-suffixes="fabric.microsoft.com"
```
