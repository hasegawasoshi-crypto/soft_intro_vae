import torch
import argparse
import os
from PIL import Image
import torchvision.transforms as transforms
import torchvision.utils as vutils

# train_soft_intro_vae.py から SoftIntroVAE モデルの定義をインポートする
# このスクリプトと同じ階層に train_soft_intro_vae.py が存在する必要がある
from train_soft_intro_vae import SoftIntroVAE

def test_autoencode(args):
    """
    学習済みモデルを用いて画像の自己符号化（再構成）を行う関数
    """
    # デバイスの設定
    device = torch.device("cuda:0" if torch.cuda.is_available() and args.device == 'cuda' else "cpu")
    print(f"Using device: {device}")

    # --------------------------------------------------------------------------
    # 1. モデルアーキテクチャのパラメータを設定
    # train_soft_intro_vae.py の設定を基に、指定されたデータセットに応じた
    # 画像サイズ、チャンネル数、ネットワーク層の情報を設定する
    # --------------------------------------------------------------------------
    if args.dataset == 'cifar10':
        image_size = 32
        ch = 3
        channels = [64, 128, 256]
    elif args.dataset in ['mnist', 'fmnist']:
        image_size = 28
        ch = 1
        channels = [64, 128]
    elif args.dataset == 'svhn':
        image_size = 32
        ch = 3
        channels = [64, 128, 256]
    elif args.dataset in ['celeb128', 'monsters128', 'custom']:
        image_size = 128
        ch = 3
        channels = [64, 128, 256, 512, 512]
    elif args.dataset == 'celeb256':
        image_size = 256
        ch = 3
        channels = [64, 128, 256, 512, 512, 512]
    else:
        raise NotImplementedError(f"Dataset '{args.dataset}' is not supported.")

    # --------------------------------------------------------------------------
    # 2. モデルの構築と学習済み重みのロード
    # --------------------------------------------------------------------------
    print("Building the model...")
    model = SoftIntroVAE(cdim=ch, zdim=args.z_dim, channels=channels, image_size=image_size).to(device)
    
    # 学習済みモデルのパスが存在するか確認
    if not os.path.exists(args.pretrained):
        raise FileNotFoundError(f"Pretrained model not found at {args.pretrained}")

    # 重みのロード
    try:
        # train_soft_intro_vae.py の save_checkpoint 関数は 'model' キーに state_dict を保存する
        state_dict = torch.load(args.pretrained, map_location=device)['model']
        model.load_state_dict(state_dict)
        print(f"Model weights loaded from {args.pretrained}")
    except KeyError:
         # 'model' キーが存在しない場合（state_dictが直接保存されている場合）
        state_dict = torch.load(args.pretrained, map_location=device)
        model.load_state_dict(state_dict)
        print(f"Model weights loaded directly from {args.pretrained}")
    except Exception as e:
        print(f"Error loading model weights: {e}")
        return

    # モデルを評価モードに設定
    model.eval()

    # --------------------------------------------------------------------------
    # 3. 画像の前処理を定義
    # --------------------------------------------------------------------------
    transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
    ])
    
    # --------------------------------------------------------------------------
    # 4. 入力画像の処理と再構成
    # --------------------------------------------------------------------------
    # 出力ディレクトリを作成
    os.makedirs(args.output_dir, exist_ok=True)
    
    # 入力パスがディレクトリかファイルかを判定
    if os.path.isdir(args.input_path):
        image_files = [os.path.join(args.input_path, f) for f in os.listdir(args.input_path) 
                       if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))]
    elif os.path.isfile(args.input_path):
        image_files = [args.input_path]
    else:
        raise FileNotFoundError(f"Input path not found: {args.input_path}")
    
    print(f"Found {len(image_files)} image(s) to process.")

    with torch.no_grad():
        for i, image_path in enumerate(image_files):
            try:
                # 画像を開き、RGBに変換
                img = Image.open(image_path).convert('RGB')
                
                # 前処理を適用し、バッチ次元を追加
                input_tensor = transform(img).unsqueeze(0).to(device)

                # モデルで再構成 (deterministic=True で平均値μを潜在変数として使用)
                _mu, _logvar, _z, recon_tensor = model(input_tensor, deterministic=True)
                
                # 元画像と再構成画像を結合
                comparison = torch.cat([input_tensor.cpu(), recon_tensor.cpu()])
                
                # 保存ファイル名を設定
                base_name = os.path.basename(image_path)
                save_name = os.path.splitext(base_name)[0] + "_reconstructed.png"
                save_path = os.path.join(args.output_dir, save_name)

                # 画像を保存 (nrow=2 で2つの画像を並べる)
                vutils.save_image(comparison, save_path, nrow=2, pad_value=1)
                
                print(f"[{i+1}/{len(image_files)}] Processed '{image_path}' and saved to '{save_path}'")

            except Exception as e:
                print(f"Failed to process {image_path}: {e}")
    
    print("\nAll processing finished.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test Autoencoder for Soft-IntroVAE")
    parser.add_argument("-i", "--input_path", type=str, required=True,
                        help="Path to the input image or directory containing images.")
    parser.add_argument("-p", "--pretrained", type=str, required=True,
                        help="Path to the pretrained model checkpoint (.pth file).")
    parser.add_argument("-o", "--output_dir", type=str, default="./reconstructed_images",
                        help="Directory to save the reconstructed images.")
    
    # モデルのアーキテクチャを決定するために学習時の設定が必要
    parser.add_argument("-d", "--dataset", type=str, required=True,
                        choices=['cifar10', 'mnist', 'fmnist', 'svhn', 'monsters128', 
                                 'celeb128', 'celeb256', 'custom'],
                        help="Dataset the model was trained on. This determines the model architecture.")
    parser.add_argument("-z", "--z_dim", type=int, default=128,
                        help="Dimension of the latent space (z), must match the trained model.")
    
    parser.add_argument("-c", "--device", type=str, default='cuda', choices=['cuda', 'cpu'],
                        help="Device to use ('cuda' or 'cpu').")
    
    args = parser.parse_args()
    
    test_autoencode(args)