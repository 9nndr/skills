//
//  OCMWebSecurityPolicy.h
//  Objective-C iOS WKWebView 合规模板
//
//  这是可复制到业务项目中的模板。复制后建议把 OCM 前缀替换为项目自己的前缀。
//  只做 URL、JS message name 和 payload 的边界校验，不实现业务能力。
//

#import <Foundation/Foundation.h>

NS_ASSUME_NONNULL_BEGIN

@interface OCMWebSecurityPolicy : NSObject

@property (nonatomic, copy, readonly) NSSet<NSString *> *allowedSchemes;
@property (nonatomic, copy, readonly) NSSet<NSString *> *allowedHosts;
@property (nonatomic, copy, readonly) NSSet<NSString *> *allowedScriptMessageNames;
@property (nonatomic, assign, readonly) NSUInteger maximumScriptMessageBodyLength;

- (instancetype)init NS_UNAVAILABLE;

- (instancetype)initWithAllowedSchemes:(NSSet<NSString *> *)allowedSchemes
                          allowedHosts:(NSSet<NSString *> *)allowedHosts
              allowedScriptMessageNames:(NSSet<NSString *> *)allowedScriptMessageNames
         maximumScriptMessageBodyLength:(NSUInteger)maximumScriptMessageBodyLength NS_DESIGNATED_INITIALIZER;

+ (instancetype)policyWithAllowedHosts:(NSSet<NSString *> *)allowedHosts
                    scriptMessageNames:(NSSet<NSString *> *)scriptMessageNames;

- (BOOL)allowsURL:(NSURL *)URL;
- (BOOL)allowsScriptMessageName:(NSString *)name;
- (BOOL)allowsScriptMessageBody:(id)body;
- (BOOL)allowsScriptMessageWithName:(NSString *)name
                               body:(id)body
                          sourceURL:(NSURL * _Nullable)sourceURL;

@end

NS_ASSUME_NONNULL_END
