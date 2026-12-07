cask "font-outlaw" do
  version "0.1.0"
  sha256 "1279944dfc7c075f7a7203e2874de131142610234731aa32dcd6db7b752daf7a"

  url "https://github.com/captjt/0utlaw-font/releases/download/v#{version}/outlaw-v#{version}.zip"
  name "Outlaw"
  desc "Custom variable typeface superfamily (Display, Sans, Mono) for 0utlaw.xyz"
  homepage "https://github.com/captjt/0utlaw-font"

  livecheck do
    url :url
    strategy :github_latest
  end

  font "outlaw-v#{version}/variable/OutlawDisplay[wght].ttf"
  font "outlaw-v#{version}/variable/OutlawSans[wght].ttf"
  font "outlaw-v#{version}/variable/OutlawMono[wght].ttf"
end
