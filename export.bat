conda env export --name reco_backend `
  | Select-String -Pattern "^prefix:" -NotMatch `  # 剔除环境路径
  | Select-String -Pattern "^  - defaults::" -NotMatch `  # 剔除源前缀
  | Select-String -Pattern "^  - conda-forge::" -NotMatch `
  | ForEach-Object { $_.Line -replace "=py.*", "" } `  # 剔除py版本后缀
  | ForEach-Object { $_.Line -replace "=h.*", "" } `    # 剔除架构后缀
  > environment.yml