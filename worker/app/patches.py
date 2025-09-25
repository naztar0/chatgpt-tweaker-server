import re

scripts_patches = {
  'chatMessagesActions': [
    re.compile(r'(=![$\w]+\.some\([$\w]+=>[$\w]+\.getAudioAssetPointers\([$\w]+\)\.length>0\))&&![$\w]+&&![$\w]+'),
    re.compile(r'(return )[$\w]+(\?[$\w]+\.jsx\([$\w]+,\{messages:[$\w]+,onModelSelect:[$\w]+}\))'),
    re.compile(r'(=)\([$\w]+=\([$\w]+=[$\w]+==null\?void 0:[$\w]+\.metadata\)==null\?void 0:[$\w]+\.system_hints\)==null\?void 0:[$\w]+\.includes\([$\w]+\.Research\)'),
    re.compile(r'(=)[$\w]+\.some\([$\w]+=>[$\w]+\.content\.content_type===[$\w]+\.MultimodalText\)'),
  ],
}
