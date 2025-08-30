import re

scripts_patches = {
  'chatMessagesActions': [
    re.compile(r'(=![$\w]+\.some\([$\w]+=>[$\w]+\.getAudioAssetPointers\([$\w]+\)\.length>0\))&&![$\w]+&&![$\w]+'),
    re.compile(r'(return )[$\w]+(\?[$\w]+\.jsx\([$\w]+,\{messages:[$\w]+,onModelSelect:[$\w]+}\))'),
    re.compile(r'(=)[$\w]+\?\.metadata\?\.system_hints\?\.includes\([$\w]+\.Research\)'),
    re.compile(r'(=)[$\w]+\.some\([$\w]+=>[$\w]+\.content\.content_type===[$\w]+\.MultimodalText\)'),
  ],
}
